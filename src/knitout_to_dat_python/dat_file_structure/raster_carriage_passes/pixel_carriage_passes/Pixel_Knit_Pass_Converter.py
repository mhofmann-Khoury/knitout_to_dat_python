"""A module containing the Pixel_Knit_Pass_Converter class, which converts rows of pixels into knit, tuck, and kick carriage passes."""

from knitout_interpreter.knitout_operations.needle_instructions import Kick_Instruction, Knit_Instruction, Knit_Pass_Instruction, Tuck_Instruction
from virtual_knitting_machine.machine_components.carriage_system.Carriage_Pass_Direction import Carriage_Pass_Direction

from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.specialized_pixel_cp_converters import Pixel_CP_With_Front_Back_Operations, Pixel_CP_With_Yarn_Converter


class Pixel_Knit_Pass_Converter(Pixel_CP_With_Yarn_Converter[Knit_Pass_Instruction], Pixel_CP_With_Front_Back_Operations[Knit_Pass_Instruction]):
    """Converts a row of pixels into a carriage pass of knit, tuck, and kick instructions (the Knit_Pass_Instruction family).

    Every slot of the row must have a knit, tuck, or kick operation color and the row must have a yarn carrier.
    All-needle operation colors produce a back bed instruction in addition to the front bed instruction.
    """

    def __init__(self, pixels: list[int], pattern_buffer: int = 4):
        super().__init__(pixels, pattern_buffer)

    def _build_instructions_of_slot(self, slot: int, comment: str | None = None) -> Knit_Instruction | Tuck_Instruction | Kick_Instruction:
        """Get the knit, tuck, or kick instruction for a specified slot.

        Args:
            slot (int): The slot to translate to knitout operations.
            comment (str | None, optional): An optional comment for the instruction. Defaults to None.

        Returns:
            Knit_Instruction | Tuck_Instruction | Kick_Instruction: The knitout instruction for the specified slot.

        Raises:
            TypeError: If the operation color at the given slot is not for a knit-pass (knit, tuck, or kick).
        """
        operation_color = self.slot_colors[slot]
        if operation_color.operation_type not in (Knit_Instruction, Tuck_Instruction, Kick_Instruction):
            raise TypeError(f"Operation color at slot {slot} is not for Knit-Passes but is {operation_color}.")
        if operation_color.is_all_needle:
            if self.direction is Carriage_Pass_Direction.Rightward:
                return operation_color.operation_type(self._get_needle_position_at_slot(slot, is_front=True), self.direction, self.carrier_set, comment)
            else:
                return operation_color.operation_type(self._get_needle_position_at_slot(slot, is_front=False), self.direction, self.carrier_set, comment)
        else:
            return operation_color.operation_type(self._get_needle_position_at_slot(slot, operation_color.is_front), self.direction, self.carrier_set, comment)

    def _build_back_instruction(self, slot: int, comment: str | None) -> Knit_Instruction | Tuck_Instruction | None:
        """Get the back-bed knit or tuck instruction of a slot for all-needle operations.

        Args:
            slot (int): The slot to translate to knitout operations.
            comment (str | None): An optional comment for the instruction.

        Returns:
            Knit_Instruction | Tuck_Instruction | None: The knitout instruction for the back operation, or None if the operation color is not for all needle knitting.

        Raises:
            KeyError: If the row has no yarn carrier option line.
            ValueError: If the yarn carrier option is empty or cannot be decoded to a carrier set.
        """
        operation_color = self.slot_colors[slot]
        back_operation = operation_color.back_operation_type
        if back_operation is not None:
            if self.direction is Carriage_Pass_Direction.Rightward:
                return back_operation(self._get_needle_position_at_slot(slot, is_front=False), self.direction, self.carrier_set, comment)
            else:
                return back_operation(self._get_needle_position_at_slot(slot, is_front=True), self.direction, self.carrier_set, comment)
        return None
