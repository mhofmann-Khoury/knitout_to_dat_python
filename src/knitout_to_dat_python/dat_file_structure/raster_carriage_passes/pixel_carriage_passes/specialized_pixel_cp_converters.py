"""Mixin classes that add yarn handling and front/back operation handling to Pixel_Carriage_Pass_Converters.

The family-specific converters combine these with the Pixel_Carriage_Pass_Converter base class.
Pixel_CP_With_Yarn_Converter adds the yarn carrier set and yarn-inserting-hook handling used by knit, miss, and split passes.
Pixel_CP_With_Front_Back_Operations adds the front and back needle operations used by all-needle knit and drop passes.
"""

from knitout_interpreter.knitout_execution_structures.Carriage_Pass import Carriage_Pass
from knitout_interpreter.knitout_operations.carrier_instructions import Hook_Instruction, Inhook_Instruction, Outhook_Instruction
from knitout_interpreter.knitout_operations.needle_instructions import Drop_Instruction, Kick_Instruction, Knit_Pass_Instruction, Miss_Instruction, Split_Instruction
from knitout_interpreter.knitout_operations.Pause_Instruction import Pause_Instruction
from knitout_interpreter.knitout_operations.Rack_Instruction import Rack_Instruction
from virtual_knitting_machine.machine_components.yarn_management.Yarn_Carrier_Set import Yarn_Carrier_Set

from knitout_to_dat_python.dat_file_structure.dat_codes.option_lines import Right_Option_Lines
from knitout_to_dat_python.dat_file_structure.dat_codes.option_value_colors import Hook_Operation_Color
from knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.Pixel_Carriage_Pass_Converter import Pixel_Carriage_Pass_Converter


def pixel_to_carriers(pixel_value: int) -> Yarn_Carrier_Set:
    """Convert a pixel value back to a yarn carrier set.

    This function mirrors the inverse logic of carriers_to_int() to decode pixel values from DAT files back into yarn carrier sets.
    It handles the special encoding used for carrier combinations, particularly the special cases involving carrier 10.

    Args:
        pixel_value (int): Integer pixel value from DAT file representing carrier information.

    Returns:
        Yarn_Carrier_Set: Yarn carrier set containing the decoded carrier numbers (each 1-10), or an Empty Carrier Set if no carriers are specified (pixel_value is 0 or 255).

    Raises:
        ValueError: If the pixel value is 0 or 255 (no carriers) or cannot be decoded to a valid carrier set.

    Note:
        Pixel value encoding rules:
        * NO_CARRIERS (0 or 255) -> ValueError
        * Single carriers: pixel value = carrier number (1-10)
        * Two carriers: decode concatenated numbers with special handling for carrier 10
    """
    # Handle no carriers case
    if pixel_value == 0 or pixel_value == 255:  # NO_CARRIERS
        raise ValueError("Carrier Value is Empty Set")

    # Handle single carriers (1-10)
    if 1 <= pixel_value <= 10:
        return Yarn_Carrier_Set([pixel_value])

    # Handle two-carrier combinations
    pixel_str = str(pixel_value)

    # Case: carrier 10 is leading (format: "10X" where X is 1-9)
    if pixel_str.startswith("10") and len(pixel_str) == 3:
        second_carrier = int(pixel_str[2])
        if 1 <= second_carrier <= 9:
            return Yarn_Carrier_Set([10, second_carrier])

    # Case: carrier 10 is following (format: "X0" where X is 2-9, not 1)
    if pixel_str.endswith("0") and len(pixel_str) == 2:
        first_carrier = int(pixel_str[0])
        if 2 <= first_carrier <= 9:  # carrier_ids[0] != 1
            return Yarn_Carrier_Set([first_carrier, 10])

    # Case: regular two single-digit carriers (format: "XY" where X,Y are 1-9)
    if len(pixel_str) == 2:
        first_carrier = int(pixel_str[0])
        second_carrier = int(pixel_str[1])
        if 1 <= first_carrier <= 9 and 1 <= second_carrier <= 9:
            return Yarn_Carrier_Set([first_carrier, second_carrier])

    # If we can't decode it, return empty list and warn
    raise ValueError(f"Could not decode carrier value {pixel_value} to carrier set")


class Pixel_CP_With_Yarn_Converter[Pass_Instruction_Type: Knit_Pass_Instruction | Miss_Instruction | Split_Instruction](Pixel_Carriage_Pass_Converter[Pass_Instruction_Type]):
    """A Pixel_Carriage_Pass_Converter for carriage passes that use yarn carriers (knit, tuck, kick, miss, and split passes).

    Adds the carrier set of the pass and the yarn-inserting-hook operations (inhook, releasehook, and outhook) specified by the row's right option lines.
    """

    def __init__(self, pixels: list[int], pattern_buffer: int = 4):
        """Initialize the Pixel_CP_With_Yarn_Converter.

        Args:
            pixels (list[int]): The list of pixel values representing a row of DAT file data.
            pattern_buffer (int, optional): Buffer space around the pattern. Defaults to 4.

        Raises:
            ValueError: If the row cannot be parsed (see :class:`Pixel_Carriage_Pass_Converter`).
        """
        super().__init__(pixels, pattern_buffer)

    @property
    def hook_operation(self) -> Hook_Operation_Color:
        """Get the hook operation for the carriage pass.

        Returns:
            Hook_Operation_Color: The Hook operation for the carriage pass.

        Raises:
            KeyError: If the row has no hook operation option line.
            ValueError: If the option value is not a valid hook operation color.
        """
        hook_color = Hook_Operation_Color(self.right_option_line_settings[Right_Option_Lines.Hook_Operation])
        if hook_color is Hook_Operation_Color.ReleaseHook_Operation:
            raise ValueError("Releasehook carriage pass does not have yarn-carriers or operations")
        return hook_color

    @property
    def carrier_set(self) -> Yarn_Carrier_Set:
        """Get the carrier set to be used in this carriage pass.

        Returns:
            Yarn_Carrier_Set: The carrier set to be used in this carriage pass.

        Raises:
            KeyError: If the row has no yarn carrier option line.
            ValueError: If the carrier option value is empty (0 or 255) or cannot be decoded to a carrier set.
        """
        return pixel_to_carriers(self.right_option_line_settings[Right_Option_Lines.Yarn_Carrier_Number])

    @property
    def holding_hook_carrier(self) -> int:
        """Get the yarn-inserting-hook's carrier value.

        Returns:
            int : The yarn-inserting-hook's carrier value, or 0 if no carrier is on the gripper.

        Raises:
            KeyError: If the row has no yarn carrier or hook operation option line.
            ValueError: If the carrier option is empty or cannot be decoded, if a two-carrier set does not start with carrier 10 or the hook operation is not an outhook,
                or if the carrier set has more than two carriers.
        """
        if len(self.carrier_set) == 1:
            return self.carrier_set.carrier_ids[0]
        elif len(self.carrier_set) == 2:
            if self.carrier_set.carrier_ids[0] != 10:
                raise ValueError(f"Expected outhook carrier but got long carrier set of {self.carrier_set}")
            if self.hook_operation is not Hook_Operation_Color.Out_Hook_Operation:
                raise ValueError(f"Got outhook carrier on gripper but hook operation is {self.hook_operation}")
            return self.carrier_set.carrier_ids[1]
        else:
            raise ValueError(f"Unexpected carrier set of more than 2 carriers: {self.carrier_set}")

    def get_hook_instruction(self) -> None | Inhook_Instruction | Outhook_Instruction:
        """Get the hook instruction associated with this carriage pass.

        Returns:
            Inhook_Instruction | Outhook_Instruction | None: None if this carriage pass does not have a hook instruction. Otherwise, the hook instruction associated with the pass.

        Raises:
            KeyError: If the row has no hook operation or yarn carrier option line.
            ValueError: If release_carrier is None when a releasehook operation is specified, if an inhook or outhook operation has an empty or invalid carrier on the hook,
                or if the carrier set is invalid (see :attr:`holding_hook_carrier`).
        """
        if self.hook_operation is Hook_Operation_Color.No_Hook_Operation:
            return None
        elif self.hook_operation is Hook_Operation_Color.In_Hook_Operation:
            if self.holding_hook_carrier == 0:
                raise ValueError("Expected to inhook a real carrier, not an empty carrier of 0")
            return Inhook_Instruction(self.holding_hook_carrier)
        else:
            if self.holding_hook_carrier == 0:
                raise ValueError("Expected to outhook a real carrier, not an empty carrier of 0")
            return Outhook_Instruction(self.holding_hook_carrier)

    def get_execution_process(self, release_carrier: int | None = None) -> list[Rack_Instruction | Pause_Instruction | Hook_Instruction | Carriage_Pass[Pass_Instruction_Type]]:
        """Get the complete execution process for this carriage pass.

        Returns a list of instructions and carriage passes in the correct execution order, including rack instructions, pause instructions, hook instructions, and the main carriage pass operation.

        Args:
            release_carrier (int | None, optional): The current carrier on the yarn-inserting hook to release. Defaults to None.

        Returns:
            list[Rack_Instruction | Pause_Instruction | Hook_Instruction | Carriage_Pass[Pass_Instruction_Type]]: A list of knitout instructions and the carriage pass used to execute this portion of the knitting process.
        """
        execution = super().get_execution_process(release_carrier)
        if self.hook_operation is Hook_Operation_Color.In_Hook_Operation:
            insert_index = 1 + (1 if self.has_prior_pause else 0)
            inhook_instruction = self.get_hook_instruction()
            if inhook_instruction is not None:
                execution.insert(insert_index, inhook_instruction)
        elif self.hook_operation is Hook_Operation_Color.Out_Hook_Operation:
            outhook_instruction = self.get_hook_instruction()
            if outhook_instruction is not None:
                execution.append(outhook_instruction)
        return execution


class Pixel_CP_Only_Kicks(Pixel_Carriage_Pass_Converter[Kick_Instruction]):
    """A Pixel_Carriage_Pass_Converter for carriage passes with only front and back needle operations (knit, tuck, kick, and drop passes).

    Operation colors for all-needle knitting produce a back-bed instruction in addition to the front-bed instruction of the slot.
    """

    def __init__(self, pixels: list[int], pattern_buffer: int = 4):
        super().__init__(pixels, pattern_buffer)

    @property
    def carrier_set(self) -> Yarn_Carrier_Set:
        """
        Returns:
            Yarn_Carrier_Set: The carrier set to be used in this carriage pass. Allowed to be an empty set
        """
        carrier_number = self.right_option_line_settings[Right_Option_Lines.Yarn_Carrier_Number]
        if carrier_number == 0 or carrier_number == 255:
            return Yarn_Carrier_Set([])
        return pixel_to_carriers(carrier_number)

    def _build_instructions_of_slot(self, slot: int, comment: str | None = None) -> Kick_Instruction:
        operation_color = self.slot_colors[slot]
        if operation_color.operation_type is not Kick_Instruction:
            raise TypeError(f"Operation color at slot {slot} is not a kickback, but is {operation_color}.")
        return Kick_Instruction(slot - 1, self.direction, self.carrier_set, comment)


class Pixel_CP_With_Front_Back_Operations[Pass_Instruction_Type: Knit_Pass_Instruction | Drop_Instruction](Pixel_Carriage_Pass_Converter[Pass_Instruction_Type]):
    """A Pixel_Carriage_Pass_Converter for carriage passes with front and back needle operations (knit, tuck, kick, and drop passes).

    Operation colors for all-needle knitting produce a back-bed instruction in addition to the front-bed instruction of the slot.
    """

    def __init__(self, pixels: list[int], pattern_buffer: int = 4):
        super().__init__(pixels, pattern_buffer)

    def _build_back_instruction(self, slot: int, comment: str | None) -> Pass_Instruction_Type | None:
        """Build the back-bed instruction of a slot for all-needle operations.

        Abstract: implemented by the subclass for each instruction family.

        Args:
            slot (int): The slot to translate to knitout operations.
            comment (str | None): An optional comment for the instruction.

        Returns:
            Pass_Instruction_Type | None: The knitout instruction for the back operation, or None if the operation color is not for all needle knitting.

        Raises:
            NotImplementedError: Always, in this base class. Subclasses must override this method.
        """
        raise NotImplementedError("Implemented at lower level")

    def _build_instructions(self) -> list[Pass_Instruction_Type]:
        """Build the front and back instructions of every slot in the order that the carriage pass executes them.

        Returns:
            list[Pass_Instruction_Type]: The instructions of the carriage pass in execution order. All-needle slots add their back instruction after their front instruction.

        Raises:
            NotImplementedError: If the subclass does not implement the instruction building methods.
            TypeError: If the operation color of any slot is not for this converter's instruction family.
            ValueError: If a slot has an all-needle operation but the row is not racked for all-needle knitting.
        """
        instructions_in_order: list[Pass_Instruction_Type] = []
        for slot in self._slots_in_operation_order:
            main_instruction = self._build_instructions_of_slot(slot)
            instructions_in_order.append(main_instruction)
            back_instruction = self._build_back_instruction(slot, None)
            if back_instruction is not None:
                if not self.is_all_needle_rack:
                    raise ValueError(f"{self.slot_colors[slot]} operation at slot {slot} requires all needle knitting racking")
                instructions_in_order.append(back_instruction)
        return instructions_in_order
