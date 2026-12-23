from typing import Any

from tests.resources.load_ks_resources import load_test_knitscript_to_knitout_to_old_dat
from tests.resources.load_test_resources import get_test_output_path


def make_ground_truth_dat(ks_file: str, output_prefix: str, **ks_kwargs: Any) -> tuple[str, str]:
    """Convert the given knitscript file to the ground truth knitout file and dat file from the JavaScript compiler.

    Args:
        ks_file (str): The name of the knitscript file in the test/resources folder.
        output_prefix (str): The prefix to use for the output knitout and dat files.
        ks_kwargs (Any): The keyword arguments to pass to the knitscript compiler.

    Returns:
        tuple[str, str]: The names of the ground truth DAT and knitout files.
    """
    original_k_file = str(get_test_output_path(f"{output_prefix}.k"))
    js_dat_file_name = str(get_test_output_path(f"{output_prefix}_js.dat"))
    load_test_knitscript_to_knitout_to_old_dat(ks_file, original_k_file, js_dat_file_name, **ks_kwargs)
    return js_dat_file_name, original_k_file


if __name__ == "__main__":
    make_ground_truth_dat("pauses.ks", "pauses", c=1, pattern_width=4, pattern_height=4)