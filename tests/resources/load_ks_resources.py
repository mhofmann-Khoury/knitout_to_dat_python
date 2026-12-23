"""Module provides helper functions to convert Knit Script resources into knitout and dat files for testing."""

import builtins
from contextlib import contextmanager
from pathlib import Path
from typing import Sequence

from knit_graphs.Knit_Graph import Knit_Graph
from knit_script.interpret_knit_script import knit_script_to_knitout
from knit_script.knit_script_interpreter import knit_script_context
from knit_script.knit_script_interpreter.knitscript_logging.knitscript_logger import Knit_Script_Logger, KnitScript_Error_Log, KnitScript_Warning_Log
from knitout_interpreter.knitout_execution import Knitout_Executer
from knitout_interpreter.knitout_language.Knitout_Parser import parse_knitout
from knitout_interpreter.knitout_operations.Header_Line import Knitout_Header_Line
from knitout_interpreter.knitout_operations.Knitout_Line import Knitout_Comment_Line, Knitout_Line
from knitout_interpreter.run_knitout import run_knitout
from virtual_knitting_machine.Knitting_Machine import Knitting_Machine

from resources.compile_knitout import compile_knitout
from tests.resources.load_test_resources import get_test_output_path, load_test_resource


@contextmanager
def _redirect_knitscript_error_output():
    missing_open = object()
    original_open = getattr(knit_script_context, "open", missing_open)

    def open_test_output(file, *args, **kwargs):
        if file == "error.k":
            file = get_test_output_path(file)
        open_function = builtins.open if original_open is missing_open else original_open
        return open_function(file, *args, **kwargs)

    knit_script_context.open = open_test_output
    try:
        yield
    finally:
        if original_open is missing_open:
            del knit_script_context.open
        else:
            knit_script_context.open = original_open


def _clean_knitout(executer: Knitout_Executer):
    clean_instructions = []
    for instruction in executer.executed_instructions:
        instruction.comment = None
        if not isinstance(instruction, Knitout_Comment_Line):
            clean_instructions.append(instruction)
    executer.executed_instructions = clean_instructions


def knit_script_to_knitout_to_dat(pattern: str, knitout_name: str, dat_name: str | None = None, pattern_is_filename: bool = False, **python_variables) -> tuple[Knit_Graph, Knitting_Machine]:
    """
    Processes a knit script pattern into knitout and a dat file for shima seiki machines and returns the resulting knit graph from the operations.
    :param pattern_is_filename: If true, the pattern is a filename.
    :param dat_name: Output location for dat file.
    If none, dat file shares the name with knitout.
    :param knitout_name: The output location for knitout.
    :param pattern: The knit script pattern or a file containing it.
    :param python_variables: Python variables to load into scope.
    :return: The KnitGraph constructed during parsing on a virtual machine
    """
    knitout_path = str(get_test_output_path(knitout_name))
    with _redirect_knitscript_error_output():
        knit_graph, machine_state = knit_script_to_knitout(pattern, knitout_path, pattern_is_filename=pattern_is_filename, **python_variables)
    success = compile_knitout(knitout_path, dat_name)
    assert success, f"Dat file could not be produced from {knitout_path}"
    return knit_graph, machine_state

def load_test_knitout_to_dat(k_name: str, dat_name: str) -> tuple[str, str]:
    """
    Executes the knitout in the given resource file and generates a cleaned version without comments.
    Args:
        k_name (str): The name of the knitout file in the test resources' folder.
        dat_name (str): The name of the dat file to generate from the cleaned knitout instructions.

    Returns:
        tuple[str, str]: A tuple of the name with the file path information of the knitout resource file.
    """
    test_k_name = load_test_resource(k_name)
    knitout, _machine, _graph = run_knitout(test_k_name)
    knitout_executer = Knitout_Executer(knitout)
    _clean_knitout(knitout_executer)
    clean_k_name = str(get_test_output_path(f"{Path(test_k_name).stem}_clean.k"))
    knitout_executer.write_executed_instructions(clean_k_name)
    success = compile_knitout(clean_k_name, dat_name)
    assert success, f"Dat file could not be produced from {clean_k_name}"
    return test_k_name, clean_k_name


def count_lines(k_name: str, exclude_types=None, include_types: set[type] | None = None) -> int:
    """

    Args:
        k_name: The name of the knitout resource file.
        exclude_types: The set of knitout line types to exclude from the count. (E.g., skip count of header lines)
        include_types: The set of knitout line types to include in the count.
            If there are no inclusion types, all knitout lines are included.

    Returns:
        The count of knitout lines that match the given inclusion and exclusion types.
    """
    klines = parse_knitout(k_name, pattern_is_file=True)
    if exclude_types is None:
        exclude_types = {Knitout_Header_Line}
    if include_types is None:
        include_types: set[type] = set()
    if len(exclude_types) == len(include_types) == 0:
        return len(klines)

    def _included(line: Knitout_Line) -> bool:
        if include_types is None or len(include_types) == 0:
            return True
        else:
            return type(line) in include_types

    def _excluded(line: Knitout_Line) -> bool:
        return type(line) in exclude_types

    return len(set(k for k in klines if _included(k) and not _excluded(k)))


def load_test_knitscript_to_knitout(test_knitscript_filename: str, test_knitout_filename: str, **python_variables) -> None:
    """
    Generates a knitout file in the test output directory that corresponds to the parameterized run of the given knitscript file.
    Args:
        test_knitscript_filename: The name of the knitscript to run from the test/resources package.
        test_knitout_filename: The name of the knitout file to generate.
        **python_variables: The keyword parameters to pass to the knitscript run.
    """
    test_knitscript_filename = load_test_resource(test_knitscript_filename)
    with _redirect_knitscript_error_output():
        _knitgraph, _knitting_machine = knit_script_to_knitout(
            test_knitscript_filename,
            str(get_test_output_path(test_knitout_filename)),
            pattern_is_filename=True,
            info_logger=Knit_Script_Logger(log_to_console=False, log_to_file=False),
            warning_logger=KnitScript_Warning_Log(),
            error_logger=KnitScript_Error_Log(),
            **python_variables,
        )


def load_test_knitscript_to_knitout_to_old_dat(test_knitscript_filename: str, test_knitout_filename: str, test_dat_name: str, **python_variables) -> None:
    """
    Generates a knitout file and dat file from the original JS Dat compiler in the test output directory that corresponds to the parameterized run of the given knitscript file.
    Args:
        test_dat_name: The name of the dat file to generate with the old js dat compiler.
        test_knitscript_filename: The name of the knitscript to run from the test/resources package.
        test_knitout_filename: The name of the knitout file to generate.
        **python_variables: The keyword parameters to pass to the knitscript run.
    """
    load_test_knitscript_to_knitout(test_knitscript_filename, test_knitout_filename, **python_variables)
    success = compile_knitout(test_knitout_filename, test_dat_name)
    assert success, f"Dat file could not be produced from {test_knitout_filename}"
