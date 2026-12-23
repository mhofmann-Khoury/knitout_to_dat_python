"""A module containing the Pixel_Drop_Pass_Converter class, which converts rows of pixels into drop carriage passes."""

from knitout_interpreter.knitout_operations.needle_instructions import Drop_Instruction, Knit_Instruction, Tuck_Instruction
from virtual_knitting_machine.machine_components.carriage_system.Carriage_Pass_Direction import Carriage_Pass_Direction

from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.specialized_pixel_cp_converters import Pixel_CP_With_Front_Back_Operations


class Pixel_Drop_Pass_Converter(Pixel_CP_With_Front_Back_Operations[Drop_Instruction]):
    """Converts a row of pixels into a carriage pass of Drop_Instructions.

    Drops are encoded as knit or tuck operation colors in a row with an empty yarn carrier, so every slot of the row must have a knit or tuck operation color.
    All-needle operation colors produce a drop on the back bed in addition to the front bed drop.
    """

    def __init__(self, pixels: list[int], pattern_buffer: int = 4):
        super().__init__(pixels, pattern_buffer)
        self.direction: Carriage_Pass_Direction = Carriage_Pass_Direction.Rightward
        """Carriage_Pass_Direction: The direction of the carriage pass. Rightward for drop passes."""

    def _build_instructions_of_slot(self, slot: int, comment: str | None = None) -> Drop_Instruction:
        """Get the drop instruction for a specified slot.

        Converts the operation color at a given slot into a drop of the needle at that slot. Drops are encoded as knit or tuck operation colors.

        Args:
            slot (int): The slot to translate to knitout operations.
            comment (str | None, optional): An optional comment for the instruction. Defaults to None.

        Returns:
            Drop_Instruction: The knitout instruction for the specified slot.

        Raises:
            TypeError: If the operation color at the given slot is not a knit or tuck operation color (which encode drops).
        """
        operation_color = self.slot_colors[slot]
        if operation_color.operation_type not in (Knit_Instruction, Tuck_Instruction):  # Drops are knits or tucks without a carrier.
            raise TypeError(f"Operation color at slot {slot} is not for Drop but is {operation_color}.")
        if operation_color.is_all_needle:
            return Drop_Instruction(self._get_needle_position_at_slot(slot, is_front=True), comment)
        else:
            return Drop_Instruction(self._get_needle_position_at_slot(slot, operation_color.is_front), comment)

    def _build_back_instruction(self, slot: int, comment: str | None) -> Drop_Instruction | None:
        """Get the back-bed drop instruction of a slot for all-needle operations.

        Args:
            slot (int): The slot to translate to knitout operations.
            comment (str | None): An optional comment for the instruction.

        Returns:
            Drop_Instruction | None: The back-needle drop operation, or None if the operation color is not for all needle knitting.
        """
        operation_color = self.slot_colors[slot]
        back_operation = operation_color.back_operation_type
        if back_operation is not None:
            return Drop_Instruction(self._get_needle_position_at_slot(slot, is_front=False), comment=comment)
        return None
