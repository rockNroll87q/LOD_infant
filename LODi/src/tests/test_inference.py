"""Small inference regressions; run from LODi/src with:

    python -m unittest discover -s tests -v

These checks use tiny NIfTI fixtures. Model loading and prediction are stubbed;
they exercise orchestration, real postprocessing, and crop geometry without
running the full 256-cubed network or establishing segmentation accuracy.
"""

from pathlib import Path
import tempfile
import unittest
from unittest import mock

import nibabel as nib
import numpy as np

import inference


class InferenceRegressionTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory(prefix="lodi_predicted_")
        self.addCleanup(self.temporary_directory.cleanup)
        self.root = Path(self.temporary_directory.name)
        self.labels = np.ones((3, 4, 5), dtype=np.uint8)
        self.affine = np.array([
            [-2.0, 0.0, 0.0, 12.0],
            [0.0, 0.0, 4.0, -7.0],
            [0.0, -3.0, 0.0, 20.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

    def make_input(self, name="subject_T1w.nii.gz"):
        path = self.root / name
        nib.save(nib.Nifti1Image(self.labels.astype(np.float32), self.affine), str(path))
        return path

    def fake_predict_volume(self, model, input_path, output_directory, normalisation,
                            save_prob_map=False, save_T1w=False):
        """Write tiny output fixtures using the public inference filename contract."""
        stem = Path(input_path).name[:-len(".nii.gz")]
        prediction = Path(output_directory) / (stem + "_predicted_volume.nii.gz")
        nib.save(nib.Nifti1Image(self.labels, self.affine), str(prediction))
        if save_prob_map:
            probabilities = np.eye(7, dtype=np.float32)[self.labels]
            probability_path = Path(output_directory) / (stem + "_prob_map_volume.nii.gz")
            nib.save(nib.Nifti1Image(probabilities, self.affine), str(probability_path))
        return str(prediction)

    def run_inference(self, input_path, output_directory, postprocessing):
        with mock.patch.object(inference, "load_training_model", return_value=(object(), "z_score_volume")), \
             mock.patch.object(inference, "predict_volume", side_effect=self.fake_predict_volume), \
             mock.patch.object(inference.tf.keras.utils, "plot_model"):
            return inference.inference_on_volume(
                training_name="1ftnu3f6",
                vol_in=str(input_path),
                out_folder=str(output_directory),
                POST_PROCESSING=postprocessing,
                print_outcome=False,
            )

    def test_no_postprocessing_returns_the_raw_saved_segmentation(self):
        input_path = self.make_input()
        prediction_path, segmentation = self.run_inference(
            input_path, self.root / "results", postprocessing=False
        )

        self.assertTrue(Path(prediction_path).is_file())
        np.testing.assert_array_equal(segmentation, self.labels)
        np.testing.assert_array_equal(
            np.asarray(nib.load(prediction_path).dataobj), self.labels
        )
        self.assertEqual(list(Path(prediction_path).parent.glob("*_prob_map_volume.nii.gz")), [])

    def test_empty_input_is_rejected_before_model_loading_or_output_creation(self):
        input_directory = self.root / "empty_inputs"
        input_directory.mkdir()
        (input_directory / "notes.txt").write_text("No NIfTI input images here.")
        output_directory = self.root / "results"

        with mock.patch.object(inference, "load_training_model") as load_model:
            with self.assertRaisesRegex(ValueError, r"No \.nii\.gz input images found"):
                inference.inference_on_volume(
                    "1ftnu3f6", str(input_directory), str(output_directory), True
                )
        load_model.assert_not_called()
        self.assertFalse(output_directory.exists())

    def test_postprocessing_preserves_predicted_in_subject_and_directory_names(self):
        input_path = self.make_input("subject_predicted_T1w.nii.gz")
        prediction_path, segmentation = self.run_inference(
            input_path, self.root / "predicted_results", postprocessing=True
        )

        prediction_path = Path(prediction_path)
        self.assertEqual(prediction_path.name, "subject_predicted_T1w_predicted_volume.nii.gz")
        self.assertEqual(prediction_path.parent.parent.name, "predicted_results")
        probability_path = prediction_path.parent / "subject_predicted_T1w_prob_map_volume.nii.gz"
        self.assertTrue(probability_path.is_file())
        self.assertEqual(nib.load(str(probability_path)).shape, self.labels.shape + (7,))
        np.testing.assert_array_equal(segmentation, self.labels)

    def test_high_end_crop_preserves_voxel_world_coordinates(self):
        target_shape = (4, 5, 6)
        input_data = np.arange(7 * 8 * 9, dtype=np.int16).reshape((7, 8, 9))
        expected_data = input_data[:4, :5, :6]

        for name, affine in (("identity", np.eye(4)), ("scaled_lia", self.affine)):
            with self.subTest(affine=name):
                input_path = self.root / (name + ".nii.gz")
                output_directory = self.root / (name + "_output")
                output_directory.mkdir()
                nib.save(nib.Nifti1Image(input_data, affine), str(input_path))

                # Isolate crop geometry from the separate orientation resampling
                # step for the identity/RAS case. The LIA fixture needs no conform.
                # Every axis is cropped to the target, so padding is not involved.
                with mock.patch.object(inference, "Shape_needed", target_shape), \
                     mock.patch.object(inference, "conform", side_effect=lambda image, **kwargs: image):
                    cropped, saved_path = inference.preprocessing_t1w(
                        str(input_path), str(output_directory)
                    )

                self.assertEqual(cropped.shape, target_shape)
                np.testing.assert_array_equal(np.asarray(cropped.dataobj), expected_data)
                np.testing.assert_allclose(cropped.affine, affine)
                np.testing.assert_allclose(nib.load(saved_path).affine, affine)
                for voxel in ((0, 0, 0, 1), (3, 4, 5, 1)):
                    np.testing.assert_allclose(cropped.affine @ voxel, affine @ voxel)


if __name__ == "__main__":
    unittest.main()
