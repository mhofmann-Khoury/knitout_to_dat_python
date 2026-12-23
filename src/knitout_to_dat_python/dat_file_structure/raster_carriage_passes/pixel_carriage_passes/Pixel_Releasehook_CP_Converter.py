from knitout_interpreter.knitout_execution_structures.Carriage_Pass import Carriage_Pass
from knitout_interpreter.knitout_operations.carrier_instructions import Hook_Instruction, Releasehook_Instruction
from knitout_interpreter.knitout_operations.needle_instructions import Kick_Instruction
from knitout_interpreter.knitout_operations.Pause_Instruction import Pause_Instruction
from knitout_interpreter.knitout_operations.Rack_Instruction import Rack_Instruction
from virtual_knitting_machine.machine_components.carriage_system.Carriage_Pass_Direction import Carriage_Pass_Direction

from knitout_to_dat_python.dat_file_structure.dat_codes.option_lines import Right_Option_Lines
from knitout_to_dat_python.dat_file_structure.dat_codes.option_value_colors import Hook_Operation_Color
from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.specialized_pixel_cp_converters import Pixel_CP_Only_Kicks


class Pixel_Releasehook_CP_Converter(Pixel_CP_Only_Kicks):

    def __init__(self, pixels: list[int], pattern_buffer: int = 4):
        """
        Args:
            pixels (list[int]): The list of pixel values representing a row of DAT file data.
            pattern_buffer (int, optional): Buffer space around the pattern. Defaults to 4.
        """
        super().__init__(pixels, pattern_buffer)
        if self.hook_operation is not Hook_Operation_Color.ReleaseHook_Operation:
            raise ValueError("Releasehook carriage pass must be marked as having a releasehook operation")
        if self.direction != Carriage_Pass_Direction.Leftward:
            raise ValueError("Releasehook carriage pass must be marked as having a leftward direction")

    @property
    def hook_operation(self) -> Hook_Operation_Color:
        """Get the hook operation for the carriage pass.

        Returns:
            Hook_Operation_Color: The Hook operation for the carriage pass.

        Raises:
            KeyError: If the row has no hook operation option line.
            ValueError: If the option value is not a valid hook operation color.
        """
        return Hook_Operation_Color(self.right_option_line_settings[Right_Option_Lines.Hook_Operation])

    def get_execution_process(self, release_carrier: int | None = None) -> list[Rack_Instruction | Pause_Instruction | Hook_Instruction | Carriage_Pass[Kick_Instruction]]:
        """Get the complete execution process for this carriage pass.

        Returns a list of instructions and carriage passes in the correct execution order, including rack instructions, pause instructions, hook instructions, and the main carriage pass operation.

        Args:
            release_carrier (int): The current carrier on the yarn-inserting hook to release. Defaults to None.

        Returns:
            list[Rack_Instruction | Pause_Instruction | Hook_Instruction | Carriage_Pass[Kick_Instruction]]:
                A list of knitout instructions and the carriage pass used to execute this portion of the knitting process.
        """
        if release_carrier is None:
            raise ValueError("Release carrier must be specified.")
        execution = super().get_execution_process(release_carrier)
        insert_index = 1 + (1 if self.has_prior_pause else 0)
        execution.insert(insert_index, Releasehook_Instruction(release_carrier))
        return execution
