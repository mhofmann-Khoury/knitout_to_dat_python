"""A module containing the Pixel_Split_Pass_Converter class, which converts rows of pixels into split carriage passes."""

from knitout_interpreter.knitout_operations.needle_instructions import Split_Instruction

from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.specialized_pixel_cp_converters import Pixel_CP_With_Yarn_Converter


class Pixel_Split_Pass_Converter(Pixel_CP_With_Yarn_Converter[Split_Instruction]):
    """Converts a row of pixels into a carriage pass of Split_Instructions.

    Every slot of the row must have a split operation color and the row must have a yarn carrier.
    The split target needle is the needle on the opposite bed that is aligned with the split needle at the racking of the pass.
    """

    def __init__(self, pixels: list[int], pattern_buffer: int = 4):
        super().__init__(pixels, pattern_buffer)

    def _build_instructions_of_slot(self, slot: int, comment: str | None = None) -> Split_Instruction:
        """Get the split instruction for a specified slot.

        Converts the operation color at a given slot into a split from the needle at that slot to the needle aligned with it at the current racking.

        Args:
            slot (int): The slot to translate to knitout operations.
            comment (str | None, optional): An optional comment for the instruction. Defaults to None.

        Returns:
            Split_Instruction: The knitout instruction for the specified slot.

        Raises:
            TypeError: If the operation color at the given slot is not for a Split.
        """

        operation_color = self.slot_colors[slot]
        if operation_color.operation_type is not Split_Instruction:
            raise TypeError(f"Operation color at slot {slot} is not for Splits but is {operation_color}.")
        return Split_Instruction(
            self._get_needle_position_at_slot(slot, operation_color.is_front), self.direction, self._get_needle_position_at_slot(slot, not operation_color.is_front), self.carrier_set, comment
        )
