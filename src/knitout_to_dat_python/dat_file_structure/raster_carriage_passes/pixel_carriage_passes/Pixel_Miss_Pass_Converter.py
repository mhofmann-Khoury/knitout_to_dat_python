"""A module containing the Pixel_Miss_Pass_Converter class, which converts rows of pixels into miss carriage passes."""

from knitout_interpreter.knitout_operations.needle_instructions import Miss_Instruction

from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.specialized_pixel_cp_converters import Pixel_CP_With_Yarn_Converter


class Pixel_Miss_Pass_Converter(Pixel_CP_With_Yarn_Converter[Miss_Instruction]):
    """Converts a row of pixels into a carriage pass of Miss_Instructions.

    Every slot of the row must have a miss operation color and the row must have a yarn carrier.
    """

    def __init__(self, pixels: list[int], pattern_buffer: int = 4):
        super().__init__(pixels, pattern_buffer)

    def _build_instructions_of_slot(self, slot: int, comment: str | None = None) -> Miss_Instruction:
        """Get the miss instruction for a specified slot.

        Converts the operation color at a given slot into a miss of the needle at that slot in the direction and with the carrier set of the pass.

        Args:
            slot (int): The slot to translate to knitout operations.
            comment (str | None, optional): An optional comment for the instruction. Defaults to None.

        Returns:
            Miss_Instruction: The knitout instruction for the specified slot.

        Raises:
            TypeError: If the operation color at the given slot is not for a Miss.
        """
        operation_color = self.slot_colors[slot]
        if operation_color.operation_type is not Miss_Instruction:
            raise TypeError(f"Operation color at slot {slot} is not for Misses but is {operation_color}.")
        return Miss_Instruction(self._get_needle_position_at_slot(slot, operation_color.is_front), self.direction, self.carrier_set, comment)
