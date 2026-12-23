"""A module containing the Pixel_Xfer_Pass_Converter class, which converts rows of pixels into transfer carriage passes."""

from knitout_interpreter.knitout_operations.needle_instructions import Xfer_Instruction

from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.Pixel_Carriage_Pass_Converter import Pixel_Carriage_Pass_Converter


class Pixel_Xfer_Pass_Converter(Pixel_Carriage_Pass_Converter[Xfer_Instruction]):
    """Converts a row of pixels into a carriage pass of Xfer_Instructions.

    Every slot of the row must have a xfer operation color. Xfers do not use yarn, so no carrier is required.
    The target needle is the needle on the opposite bed that is aligned with the xfer needle at the racking of the pass.
    """

    def __init__(self, pixels: list[int], pattern_buffer: int = 4):
        """Initialize the converter.

        Args:
            pixels (list[int]): The list of pixel values representing a row of DAT file data.
            pattern_buffer (int, optional): Buffer space around the pattern. Defaults to 4.

        Raises:
            ValueError: If the row cannot be parsed (see :class:`Pixel_Carriage_Pass_Converter`).
        """
        super().__init__(pixels, pattern_buffer)

    def _build_instructions_of_slot(self, slot: int, comment: str | None = None) -> Xfer_Instruction:
        """Get the xfer instruction for a specified slot.

        Converts the operation color at a given slot into a transfer from the needle at that slot to the needle aligned with it at the current racking.

        Args:
            slot (int): The slot to translate to knitout operations.
            comment (str | None, optional): An optional comment for the instruction. Defaults to None.

        Returns:
            Xfer_Instruction: The knitout xfer instruction for the specified slot.

        Raises:
            TypeError: If the operation color at the given slot is not for Xfers.
        """
        operation_color = self.slot_colors[slot]
        if operation_color.operation_type is not Xfer_Instruction:
            raise TypeError(f"Operation color at slot {slot} is not for Xfers but is {operation_color}.")
        needle_1 = self._get_needle_position_at_slot(slot, operation_color.is_front)
        needle_2 = self._get_needle_position_at_slot(slot, not operation_color.is_front)
        return Xfer_Instruction(needle_1, needle_2, comment)
