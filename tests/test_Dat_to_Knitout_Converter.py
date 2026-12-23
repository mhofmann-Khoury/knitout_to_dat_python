"""Test cases for the Dat_to_Knitout_Converter class."""
from typing import Any
from unittest import TestCase

from knitout_interpreter.knitout_operations.Pause_Instruction import Pause_Instruction

from knitout_to_dat_python.knitout_to_dat import dat_to_knitout, knitout_to_dat
from tests.resources.knitout_diff import Knitout_Diff_Result, diff_knitout_files
from tests.resources.load_ks_resources import load_test_knitscript_to_knitout_to_old_dat, count_lines, load_test_knitout_to_dat
from tests.resources.load_test_resources import get_test_output_path


class TestDat_to_Knitout_Converter(TestCase):

    @staticmethod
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

    @staticmethod
    def compare_dats_from_knitout(k_file: str, output_prefix: str) -> tuple[Knitout_Diff_Result, Knitout_Diff_Result, Knitout_Diff_Result]:
        """
        Generate two dat files that correspond to the given run of knitout code.
        The first file, "<output_prefix>_js.dat" is generated with the original JS Dat compiler.
        The second file, "<output_prefix>.dat" is generated with the python Dat compiler.
        Both dat files are then converted back into knitout codes which can be compared to the original knitout.

        Args:
            k_file: The knitout file in the resources folder to execute.
            output_prefix: The prefix for the knitout and dat files.
        Returns:
            A tuple of the three knitout diff-results for: original knitout to python, original knitout to javascript, and python to javascript.
        """
        js_dat_file_name = str(get_test_output_path(f"{output_prefix}_js.dat"))
        original_k_file, clean_k_file = load_test_knitout_to_dat(k_file, js_dat_file_name)
        # Convert original k file (not cleaned) to a DAT File using this python library
        dat_file_name = str(get_test_output_path(f"{output_prefix}_py.dat"))
        knitout_to_dat(original_k_file, dat_file_name)

        # Convert the JS made dat file back to knitout
        js_k_file = str(get_test_output_path(f"{output_prefix}_js.k"))
        dat_to_knitout(js_dat_file_name, js_k_file)

        # Convert the Python made dat file back to knitout
        py_k_file = str(get_test_output_path(f"{output_prefix}_from_py.k"))
        dat_to_knitout(dat_file_name, py_k_file)

        print("\n#############################################################################")
        print(f"Compare KnitScript Generated Knitout <{original_k_file}> with Python->Dat->Knitout <{py_k_file}>")
        original_to_py_result = diff_knitout_files(original_k_file, py_k_file)
        if original_to_py_result.are_functionally_equivalent:
            original_to_py_result.simple_report()
        else:
            original_to_py_result.verbose_report()

        print("\n#############################################################################")
        print(f"Compare KnitScript Generated Knitout <{original_k_file}>  with JS->Dat->Knitout <{js_k_file}>")
        original_to_js_result = diff_knitout_files(original_k_file, js_k_file)
        if original_to_js_result.are_functionally_equivalent:
            original_to_js_result.simple_report()
        else:
            original_to_js_result.verbose_report()

        print("\n#############################################################################")
        print(f"Compare PY->Dat->Knitout <{py_k_file}> with JS->Dat->Knitout <{js_k_file}>")
        py_to_js_result = diff_knitout_files(py_k_file, js_k_file)
        if py_to_js_result.are_functionally_equivalent:
            py_to_js_result.simple_report()
        else:
            py_to_js_result.verbose_report()

        return original_to_py_result, original_to_js_result, py_to_js_result

    @staticmethod
    def compare_dats_from_ks(
            ks_file: str,
            output_prefix: str,
            shift_file1_o_to_py: int = 0,
            shift_file2_o_to_py: int = 0,
            shift_file1_o_to_js=0,
            shift_file2_o_to_js=0,
            shift_file1_py_to_js=0,
            shift_file2_py_to_js=0,
            **ks_kwargs,
    ) -> tuple[Knitout_Diff_Result, Knitout_Diff_Result, Knitout_Diff_Result]:
        """
        Generate two dat files that correspond to the given run of knitscript code.
        The first file, "<output_prefix>_js.dat" is generated with the original JS Dat compiler.
        The second file, "<output_prefix>.dat" is generated with the python Dat compiler.
        Both dat files are then converted back into knitout codes which can be compared to the original knitout generated from knitscript
        Args:
            shift_file2_py_to_js:
            shift_file1_py_to_js:
            shift_file2_o_to_js:
            shift_file1_o_to_js:
            shift_file1_o_to_py: The amount to shift needle slots by when comparing the first file.
            shift_file2_o_to_py: The amount to shift needle slots by when comparing the second file.
            ks_file: The knitscript file in the resources folder to execute.
            output_prefix: The prefix for the knitout and dat files.
            **ks_kwargs: The keyword arguments passed to the knitscript compiler.
        Returns:
            A tuple of the three knitout diff-results for: the original knitout to python, original knitout to JavaScript, and python to JavaScript.
        """
        js_dat_file_name, original_k_file = TestDat_to_Knitout_Converter.make_ground_truth_dat(ks_file, output_prefix, **ks_kwargs)

        # Convert original k file (not cleaned) to a DAT File using this python library
        dat_file_name = str(get_test_output_path(f"{output_prefix}_py.dat"))
        knitout_to_dat(original_k_file, dat_file_name)

        # Convert the JS made dat file back to knitout
        js_k_file = str(get_test_output_path(f"{output_prefix}_js.k"))
        dat_to_knitout(js_dat_file_name, js_k_file)

        # Convert the Python made dat file back to knitout
        py_k_file = str(get_test_output_path(f"{output_prefix}_from_py.k"))
        dat_to_knitout(dat_file_name, py_k_file)

        original_to_py_result = diff_knitout_files(original_k_file, py_k_file, shift_file1=shift_file1_o_to_py, shift_file2=shift_file2_o_to_py)
        if not original_to_py_result.are_functionally_equivalent:
            print("\n#############################################################################")
            print(f"Compare KnitScript Generated Knitout <{original_k_file}> with Python->Dat->Knitout <{py_k_file}>")
            original_to_py_result.verbose_report()

        original_to_js_result = diff_knitout_files(original_k_file, js_k_file, shift_file1=shift_file1_o_to_js, shift_file2=shift_file2_o_to_js)
        if not original_to_js_result.are_functionally_equivalent:
            print("\n#############################################################################")
            print(f"Compare KnitScript Generated Knitout <{original_k_file}>  with JS->Dat->Knitout <{js_k_file}>")
            original_to_js_result.verbose_report()

        py_to_js_result = diff_knitout_files(py_k_file, js_k_file, shift_file1=shift_file1_py_to_js, shift_file2=shift_file2_py_to_js)
        if not py_to_js_result.are_functionally_equivalent:
            print("\n#############################################################################")
            print(f"Compare PY->Dat->Knitout <{py_k_file}> with JS->Dat->Knitout <{js_k_file}>")
            py_to_js_result.verbose_report()

        return original_to_py_result, original_to_js_result, py_to_js_result

    def test_stst(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("stst.ks", "stst", c=1, pattern_width=10, pattern_height=10)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_rib(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("rib.ks", "rib", c=1, pattern_width=10, pattern_height=10)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_seed(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("seed.ks", "seed", c=1, pattern_width=10, pattern_height=10)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_tube(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("tube.ks", "tube", c=1, pattern_width=10, pattern_height=10)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_all_needle_jacquard(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("all_needle.ks", "all_needle", c=1, pattern_width=4, pattern_height=4)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertLessEqual(len(py_js.significant_diffs), 1, "Javascript and Python code only differ by final rack line")

    def test_short_rows(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("short_rows.ks", "shorts", c=1, pattern_width=10, pattern_height=10, base=2, shorts=2)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_jacquard_stripe(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("jacquard_stripes.ks", "jacquard_stripes", white=1, black=2, pattern_width=10, pattern_height=10)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_jacquard_merge(self):
        o_py, o_js, py_js = self.compare_dats_from_knitout("jacquard_merge.k", "jacquard_merge")

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_seed_jacquard(self):
        o_py, o_js, py_js = self.compare_dats_from_knitout("seed_jacquard.k", "seed_jacquard")

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_jacquard_seed(self):
        o_py, o_js, py_js = self.compare_dats_from_knitout("jacquard_seed.k", "jacquard_seed")

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_lace(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("lace.ks", "lace", c=1, pattern_width=10, pattern_height=10)
        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_equivalent, "Javascript and Python code differ")

    def test_xfer_rackings(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("xfer_rackings.ks", "xfer_rackings", shift_file2_o_to_py=1)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_equivalent, "Javascript and Python code differ")

    def test_intarsia(self):
        o_py, o_js, py_js = self.compare_dats_from_ks(
            "intarsia_float_block.ks", "intarsia", shift_file1_o_to_py=1, shift_file2_py_to_js=1, white=1, black=2, border=2, block_width=4, block_height=4
        )
        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_equivalent, "Javascript and Python code differ")

    def test_cable(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("cable.ks", "cable", c=1, pattern_width=12, pattern_height=10)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_plating(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("plating.ks", "plating", white=1, black=2, stripe_size=4, stripes=4, pattern_height=10)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_shift(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("shift.ks", "shift", c=1, pattern_width=10, pattern_height=10, shift=2)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_half_gauge(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("half_gauge.ks", "half_gauge", c=1, pattern_width=10, pattern_height=10)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_gauged_sheets(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("gauged_sheets.ks", "gauged_sheets", c=1, pattern_width=10, pattern_height=10)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_splits(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("splits.ks", "splits", c=1, pattern_width=10, pattern_height=10)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_pauses(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("pauses.ks", "pauses", c=1, pattern_width=4, pattern_height=4)

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

        original_k = o_py.filepath_1
        py_k = py_js.filepath_2
        js_k = o_js.filepath_1
        original_pause_count = count_lines(original_k, include_types={Pause_Instruction})
        py_pause_count = count_lines(py_k, include_types={Pause_Instruction})
        js_pause_count = count_lines(js_k, include_types={Pause_Instruction})
        self.assertEqual(original_pause_count, py_pause_count)
        self.assertEqual(original_pause_count, js_pause_count)

    def test_all_needle_racked(self):
        test_name = "all_needle_racked"
        o_py, o_js, py_js = self.compare_dats_from_ks("all_needle_racked.ks", "%s" % test_name, shift_file1_o_to_py=1, shift_file1_o_to_js=1, c=1, pattern_width=4, pattern_height=4)
        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_equivalent, "Javascript and Python code differ")

    def test_weird_carriage_moves(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("weird_carriage_moves.ks", "carriage_moves")

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_plate_row(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("plate_row.ks", "plate_row")

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_drop(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("drops.ks", "drops")

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_drop_tube(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("drop_tube.ks", "drop_tube")

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")

    def test_all_needle_drop(self):
        o_py, o_js, py_js = self.compare_dats_from_ks("all_needle_drop.ks", "all_needle_drop")

        self.assertTrue(o_py.are_functionally_equivalent, "Original and Python code differ")
        self.assertTrue(o_js.are_functionally_equivalent, "Original and Javascript code differ")
        self.assertTrue(py_js.are_functionally_equivalent, "Javascript and Python code differ")
