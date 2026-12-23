"""A module containing the factory that creates the Pixel_Carriage_Pass_Converter subclass for a row of pixels.

This parallels carriage_pass_typed_to_first_instruction in knitout-interpreter.
"""

from knitout_interpreter.knitout_operations.needle_instructions import Knit_Instruction, Miss_Instruction, Split_Instruction, Xfer_Instruction

from knitout_to_dat_python.dat_file_structure.dat_codes.operation_colors import Operation_Color
from knitout_to_dat_python.dat_file_structure.dat_codes.option_lines import Right_Option_Lines
from knitout_to_dat_python.dat_file_structure.dat_codes.option_value_colors import Hook_Operation_Color
from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.Pixel_Carriage_Pass_Converter import Pixel_Carriage_Pass_Converter
from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.Pixel_Drop_Pass_Converter import Pixel_Drop_Pass_Converter
from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.Pixel_Knit_Pass_Converter import Pixel_Knit_Pass_Converter
from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.Pixel_Miss_Pass_Converter import Pixel_Miss_Pass_Converter
from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.Pixel_Releasehook_CP_Converter import Pixel_Releasehook_CP_Converter
from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.Pixel_Split_Pass_Converter import Pixel_Split_Pass_Converter
from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.Pixel_Xfer_Pass_Converter import Pixel_Xfer_Pass_Converter
from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.specialized_pixel_cp_converters import Pixel_CP_Only_Kicks

# Union of the converter subclasses, one for each instruction family.
type Pixel_Pass_Converter_Of_Any_Family = (
    Pixel_Releasehook_CP_Converter | Pixel_CP_Only_Kicks | Pixel_Knit_Pass_Converter | Pixel_Miss_Pass_Converter | Pixel_Split_Pass_Converter | Pixel_Drop_Pass_Converter | Pixel_Xfer_Pass_Converter
)


def pixel_carriage_pass_converter_typed_to_first_slot(pixels: list[int], pattern_buffer: int = 4) -> Pixel_Pass_Converter_Of_Any_Family:
    """Create a pixel carriage pass converter that is typed to the instruction family set by the first needle slot of the row.

    This parallels carriage_pass_typed_to_first_instruction in knitout-interpreter. The family is a runtime property of the pixels so the result is a union over the possible families.

    Args:
        pixels (list[int]): The list of pixel values representing a row of DAT file data.
        pattern_buffer (int, optional): Buffer space around the pattern. Defaults to 4.

    Returns:
        Pixel_Pass_Converter_Of_Any_Family: The converter for the row of pixels.

    Raises:
        ValueError: If the pattern of the row does not contain two stopping marks, if the first slot is not a valid operation color, or if the converter for the family cannot parse the row.
        KeyError: If the first slot is a knit, tuck, kick, or drop and the row has no yarn carrier option line.

    Note:
        Only the first slot is inspected here. A slot with an operation color of another family raises a TypeError when the converter builds its instructions.
    """
    pattern = Pixel_Carriage_Pass_Converter.get_slot_pattern(pixels, pattern_buffer)
    left_most_slot, right_most_slot = Pixel_Carriage_Pass_Converter.get_stopping_slots(pattern)
    color = Operation_Color(pattern[left_most_slot])
    operation = color.operation_type
    if operation is Xfer_Instruction:
        return Pixel_Xfer_Pass_Converter(pixels, pattern_buffer)
    elif operation is Split_Instruction:
        return Pixel_Split_Pass_Converter(pixels, pattern_buffer)
    elif operation is Miss_Instruction:
        return Pixel_Miss_Pass_Converter(pixels, pattern_buffer)
    else:  # Knits, tucks, kicks, or drops
        right_options = Pixel_Carriage_Pass_Converter.read_right_options(pixels)
        carrier_int = right_options[Right_Option_Lines.Yarn_Carrier_Number]
        if carrier_int == 0 or carrier_int == 255:  # Drops if the yarn-carrier is an empty carrier
            releasehook_op = right_options[Right_Option_Lines.Hook_Operation]
            if releasehook_op is Hook_Operation_Color.ReleaseHook_Operation.value:
                return Pixel_Releasehook_CP_Converter(pixels, pattern_buffer)
            if operation is Knit_Instruction:  # Knits with no carrier are drop instructions
                return Pixel_Drop_Pass_Converter(pixels, pattern_buffer)
            return Pixel_CP_Only_Kicks(pixels, pattern_buffer)
        else:
            return Pixel_Knit_Pass_Converter(pixels, pattern_buffer)
