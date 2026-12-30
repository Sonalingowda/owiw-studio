import sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch, Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline_utils import require_free_space, configure_local_onnx
class StorageGuard(unittest.TestCase):
    def test_low_disk_preserves_checkpoint(self):
        with tempfile.TemporaryDirectory() as td:
            checkpoint=Path(td)/'frame.png';checkpoint.write_bytes(b'keep')
            with patch('pipeline_utils.shutil.disk_usage') as usage, patch.dict('os.environ', {'OWIW_MIN_FREE_GB':'5'}):
                usage.return_value.free=4*1024**3
                with self.assertRaisesRegex(RuntimeError,'Storage limit'):
                    require_free_space(td)
                self.assertEqual(checkpoint.read_bytes(),b'keep')
                usage.return_value.free=6*1024**3
                self.assertEqual(require_free_space(td),6)
    def test_runtime_telemetry_opt_out(self):
        runtime=Mock()
        configure_local_onnx(runtime)
        runtime.disable_telemetry_events.assert_called_once_with()
    def test_bad_setting(self):
        with patch.dict('os.environ',{'OWIW_MIN_FREE_GB':'nan'}):
            with self.assertRaises(ValueError):require_free_space('.')
if __name__=='__main__':unittest.main()
