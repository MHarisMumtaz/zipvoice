"""Regression checks for evidence-based PCM commitment."""

import unittest

import numpy as np

from experiments.pcm_output import PCMOutput, minimum_start_delay, pcm16


class PCMOutputTests(unittest.TestCase):
    def test_holdback_and_final_flush_preserve_contiguous_offsets(self):
        output = PCMOutput(hop=2, holdback_frames=1, max_frames=4)
        self.assertIsNone(output.accept(np.zeros(2), 1, final=False))
        first = output.accept(np.linspace(0, 0.4, 6), 3, final=False)
        self.assertEqual((first.offset, first.length), (0, 4))
        final = output.accept(np.r_[np.linspace(0, 0.4, 6), 0.5, 0.6], 4, final=True)
        self.assertEqual((final.offset, final.length), (4, 4))
        self.assertEqual(output.emitted, first.samples + final.samples)
        with self.assertRaisesRegex(RuntimeError, "closed"):
            output.accept(np.zeros(8), 4, final=True)

    def test_prefix_is_compared_against_original_bytes(self):
        output = PCMOutput(hop=1, holdback_frames=1, max_frames=4)
        first = output.accept(np.zeros(2), 2, final=False)
        output.accept(np.array([1, 0, 0]) / 32768, 3, final=False)
        self.assertEqual(output.max_drift, 1)
        previous = output.emitted
        with self.assertRaisesRegex(RuntimeError, "2 LSB"):
            output.accept(np.array([2, 0, 0, 0]) / 32768, 4, final=True)
        self.assertEqual(output.emitted, previous)
        self.assertTrue(output.emitted.startswith(first.samples))
        self.assertTrue(output.closed)

    def test_invalid_shape_or_frame_count_cannot_emit_samples(self):
        output = PCMOutput(hop=2, holdback_frames=1, max_frames=4)
        for samples, frames in ((np.zeros(3), 2), (np.zeros(10), 5), (np.zeros(0), 0)):
            with self.assertRaises(ValueError):
                output.accept(samples, frames, final=False)
        self.assertEqual(output.emitted, b"")
        self.assertEqual(output.frames, 0)

    def test_pcm_quantization_clips_signed_range(self):
        self.assertEqual(pcm16(np.array([-2.0, 0.0, 2.0])).tolist(), [-32768, 0, 32767])
        with self.assertRaises(ValueError):
            pcm16(np.array([np.nan]))

    def test_minimum_start_delay_accounts_for_late_packets_and_available_audio(self):
        self.assertIsNone(minimum_start_delay([], 24000))
        self.assertEqual(minimum_start_delay([(1.0, 24000), (1.5, 24000)], 24000), 0.0)
        self.assertEqual(
            minimum_start_delay([(1.0, 24000), (2.5, 12000), (4.0, 24000)], 24000), 1.5
        )


if __name__ == "__main__":
    unittest.main()
