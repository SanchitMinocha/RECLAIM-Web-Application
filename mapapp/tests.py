import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase


class JobFormDataTests(TestCase):
    def test_form_data_is_saved_with_uploads_and_obeys_cleanup(self):
        for delete_uploads in (False, True):
            with self.subTest(delete_uploads=delete_uploads), tempfile.TemporaryDirectory() as directory:
                with patch("mapapp.views.BASE_DIR", Path(directory)), patch(
                    "mapapp.views.should_delete_uploaded_files", return_value=delete_uploads
                ):
                    response = self.client.post(
                        "/run-reclaim/",
                        {
                            "res_name": "Test reservoir",
                            "Latitude": "12.5",
                            "extra": ["one", "two"],
                            "csrfmiddlewaretoken": "not-saved",
                            "nssc_file": SimpleUploadedFile("invalid.csv", b"wrong\n1\n"),
                        },
                        secure=True,
                        HTTP_HOST="localhost",
                    )
                self.assertEqual(response.status_code, 400)
                jobs = list((Path(directory) / "uploaded_files").iterdir())
                if delete_uploads:
                    self.assertEqual(jobs, [])
                else:
                    self.assertEqual(len(jobs), 1)
                    self.assertRegex(jobs[0].name, r"^test_reservoir_\d{8}T\d{6}Z_[0-9a-f]{8}$")
                    self.assertEqual(jobs[0].stat().st_mode & 0o777, 0o700)
                    data = json.loads((jobs[0] / "form_data.json").read_text())
                    self.assertEqual(data["res_name"], "Test reservoir")
                    self.assertEqual(data["Latitude"], "12.5")
                    self.assertEqual(data["extra"], ["one", "two"])
                    self.assertNotIn("csrfmiddlewaretoken", data)
                    self.assertTrue((jobs[0] / "invalid.csv").exists())
