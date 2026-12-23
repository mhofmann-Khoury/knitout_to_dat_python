"""A Module containing the Pixel Carriage Pass Converter Class.

This module provides functionality to convert pixel data from DAT files back into carriage pass objects and knitout instructions.
It serves as the inverse operation of the raster generation process, allowing DAT file data to be interpreted and converted back into knitting machine instructions.
"""

from typing import Any, cast

from knitout_interpreter.knitout_execution_structures.Carriage_Pass import Carriage_Pass
from knitout_interpreter.knitout_operations.carrier_instructions import Hook_Instruction
from knitout_interpreter.knitout_operations.needle_instructions import (
    Drop_Instruction,
    Knit_Pass_Instruction,
    Miss_Instruction,
    Split_Instruction,
    Xfer_Instruction,
)
from knitout_interpreter.knitout_operations.Pause_Instruction import Pause_Instruction
from knitout_interpreter.knitout_operations.Rack_Instruction import Rack_Instruction
from virtual_knitting_machine.machine_components.carriage_system.Carriage_Pass_Direction import Carriage_Pass_Direction
from virtual_knitting_machine.machine_components.needles.Needle import Needle_Position

from knitout_to_dat_python.dat_file_structure.dat_codes.dat_file_color_codes import OPTION_LINE_COUNT, STOPPING_MARK
from knitout_to_dat_python.dat_file_structure.dat_codes.operation_colors import Operation_Color
from knitout_to_dat_python.dat_file_structure.dat_codes.option_lines import Left_Option_Lines, Right_Option_Lines
from knitout_to_dat_python.dat_file_structure.dat_codes.option_value_colors import (
    Carriage_Pass_Direction_Color,
    Pause_Color,
    Rack_Direction_Color,
)


class Pixel_Carriage_Pass_Converter[Pass_Instruction_Type: Knit_Pass_Instruction | Drop_Instruction | Miss_Instruction | Split_Instruction | Xfer_Instruction]:
    """A class to convert a row of pixels into a Raster Carriage Pass.

    Like :class:`~knitout_interpreter.knitout_execution_structures.Carriage_Pass.Carriage_Pass`, this class is generic over the family of instructions in the pass (``Pass_Instruction_Type``).
    Knit, tuck, and kick operations share the ``Knit_Pass_Instruction`` family. Drop, miss, split, and xfer operations are each their own family.
    This base class is abstract: each family has a subclass that implements :meth:`_build_instructions_of_slot` and raises a ``TypeError`` if a slot of the row has an operation color from a different family.
    The family is only known once the pixels are read, so use :func:`~knitout_to_dat_python.dat_file_structure.raster_carriage_passes.pixel_carriage_passes.pixel_carriage_pass_converter_factory.pixel_carriage_pass_converter_typed_to_first_slot` to get the converter subclass for a row of pixels.

    This class takes pixel data from a DAT file row and converts it back into the corresponding carriage pass operations and instructions.
    It parses option lines, needle operations, and machine settings from the pixel representation.
    """

    def __init__(self, pixels: list[int], pattern_buffer: int = 4):
        """Initialize the Pixel_Carriage_Pass_Converter.

        Args:
            pixels (list[int]): The list of pixel values representing a row of DAT file data.
            pattern_buffer (int, optional): Buffer space around the pattern. Defaults to 4.

        Raises:
            ValueError: If an unknown option line has a non-zero value, if the left and right direction pixels do not match or are not a valid direction color,
                if the pattern does not contain two stopping marks, or if a slot in the pattern is not a valid operation color.
        """
        self.pixels: list[int] = pixels
        """list[int]: The pixel values from the DAT file row."""

        self.left_option_line_settings: dict[Left_Option_Lines, int] = Pixel_Carriage_Pass_Converter._read_left_options(self.pixels)
        """dict[Left_Option_Lines, int]: Dictionary mapping left option lines to their values."""

        self.right_option_line_settings: dict[Right_Option_Lines, int] = Pixel_Carriage_Pass_Converter.read_right_options(self.pixels)
        """dict[Right_Option_Lines, int]: Dictionary mapping right option lines to their values."""

        self._pattern: list[int] = Pixel_Carriage_Pass_Converter.get_slot_pattern(self.pixels, pattern_buffer)
        """list[int]: The pixels of the needle pattern portion of the carriage pass."""
        left_most_slot, right_most_slot = Pixel_Carriage_Pass_Converter.get_stopping_slots(self._pattern)

        self.leftmost_slot = left_most_slot
        """int: The leftmost slot with operations (initialized to maximum placeholder)."""

        self.rightmost_slot = right_most_slot
        """int: The rightmost slot with operations (initialized to minimum placeholder)."""

        self.slot_colors: dict[int, Operation_Color] = {s: Operation_Color.get_operation_color(self._pattern[s]) for s in range(self.leftmost_slot, self.rightmost_slot + 1) if self._pattern[s] != 0}
        """dict[int, Operation_Color]: Dictionary mapping slot numbers to their operation colors."""

        self.direction: Carriage_Pass_Direction = Carriage_Pass_Direction_Color.get_direction_color_from_pixels(self.pixels).get_direction()
        """Carriage_Pass_Direction: The direction of the carriage pass."""

    @property
    def pattern_width(self) -> int:
        """Get the width of the pattern from leftmost to rightmost operations.

        Returns:
            int: Width of the pattern from the leftmost to rightmost operations.
        """
        return self.rightmost_slot - self.leftmost_slot

    @property
    def _slots_in_operation_order(self) -> list[int]:
        """Get the slots with operations in the order that the carriage pass executes them.

        Returns:
            list[int]: The slots in the order of the carriage pass direction. Always rightward for Xfers and Drops.
        """
        return sorted(self.slot_colors.keys()) if self.direction is Carriage_Pass_Direction.Rightward else sorted(self.slot_colors.keys(), reverse=True)

    @property
    def stitch_number(self) -> int:
        """Get the specified stitch number for the operation.

        Returns:
            int: The specified stitch number for the operation.

        Raises:
            KeyError: If the row has no stitch number option line.
        """
        return self.right_option_line_settings[Right_Option_Lines.Stitch_Number]

    @property
    def is_all_needle_rack(self) -> bool:
        """Check if carriage pass is racked for all-needle racking.

        Returns:
            bool: True if carriage pass is racked for all-needle racking. False, otherwise.

        Raises:
            KeyError: If the row has no rack alignment option line.
        """
        return self.left_option_line_settings[Left_Option_Lines.Rack_Alignment] != 0

    @property
    def rack(self) -> int:
        """Get the racking value for the carriage pass.

        Returns:
            int: The racking value (excluding all-needle-offset) for the given carriage pass.

        Raises:
            KeyError: If the row has no rack pitch or rack direction option line.
            ValueError: If the rack direction value is not a valid rack direction color or if the rack amount is negative for a rightward rack direction.
        """
        rack_amount = self.left_option_line_settings[Left_Option_Lines.Rack_Pitch]
        rack_direction = Rack_Direction_Color(self.left_option_line_settings[Left_Option_Lines.Rack_Direction])
        if rack_direction is Rack_Direction_Color.Right:
            if rack_amount < 0:
                raise ValueError(f"Expected positive rack amount for rightward rack, got {rack_amount}")
            return rack_amount + 1
        elif rack_amount == 0:
            return rack_amount
        elif rack_direction is Rack_Direction_Color.Left:
            return -1 * abs(rack_amount)
        else:
            raise ValueError(f"Unexpected rack direction {rack_direction}, expected {Rack_Direction_Color.Left} or {Rack_Direction_Color.Right}")

    def get_rack_instruction(self) -> Rack_Instruction:
        """Get the rack instruction that should precede this carriage pass.

        Returns:
            Rack_Instruction: The rack instruction that should proceed this carriage pass.

        Raises:
            KeyError: If the row has no rack pitch, rack direction, or rack alignment option line.
            ValueError: If the rack direction is invalid (see :attr:`rack`).
        """
        rack_value: float = float(self.rack)
        if self.is_all_needle_rack:
            rack_value += 0.25
        return Rack_Instruction(rack_value)

    @property
    def knit_speed(self) -> int:
        """Get the specified speed for the carriage pass.

        Returns:
            int: The specified speed for the carriage pass.

        Raises:
            KeyError: If the row has no knit speed option line.
        """
        return self.left_option_line_settings[Left_Option_Lines.Knit_Speed]

    @property
    def has_prior_pause(self) -> bool:
        """Check if the carriage pass is set to pause.

        Returns:
            bool: True if the carriage pass is set to pause. False otherwise.

        Raises:
            KeyError: If the row has no pause option line.
        """
        return self.left_option_line_settings[Left_Option_Lines.Pause_Option] == Pause_Color.Pause.value

    def get_prior_pause(self) -> None | Pause_Instruction:
        """Get the pause instruction that should precede this carriage pass.

        Returns:
            Pause_Instruction | None: A Pause_Instruction if the carriage pass is set to pause. None otherwise.

        Raises:
            KeyError: If the row has no pause option line.
        """
        return Pause_Instruction() if self.has_prior_pause else None

    def _get_needle_position_at_slot(self, slot: int, is_front: bool, is_slider: bool = False) -> Needle_Position:
        """
        Args:
            slot (int): The slot to form a needle for.
            is_front (bool): Whether the needle is on the front bed.
            is_slider (bool, optional): Whether the needle is a slider. Defaults to False.

        Returns:
            Needle_Position: The needle position for the given specification at the given slot.
        """
        rack_shift = 0 if is_front else -1 * self.rack
        return Needle_Position(is_front=is_front, position=(slot - 1) + rack_shift, is_slider=is_slider)

    def _build_instructions_of_slot(self, slot: int, comment: str | None = None) -> Pass_Instruction_Type:
        """Build the knitout instruction for a single slot of the row.

        Abstract: implemented by the subclass for each instruction family.

        Args:
            slot (int): The slot to translate to knitout operations.
            comment (str | None, optional): An optional comment for the instruction. Defaults to None.

        Returns:
            Pass_Instruction_Type: The knitout instruction for the specified operation at the given slot.

        Raises:
            NotImplementedError: Always, in this base class. Subclasses must override this method.
            TypeError: In subclasses, if the operation color at the given slot is not for the subclass's instruction family.
        """
        raise NotImplementedError("Abstract method implemented by subclass")

    def get_carriage_pass(self) -> Carriage_Pass[Pass_Instruction_Type]:
        """Get the carriage pass that results from this row of pixels.

        Converts the parsed pixel data into a complete Carriage_Pass object with all instructions in the correct execution order based on direction.

        Returns:
            Carriage_Pass[Pass_Instruction_Type]: The carriage pass that results from this row of pixels.

        Raises:
            NotImplementedError: If called on a converter whose subclass does not implement :meth:`_build_instructions_of_slot`.
            TypeError: If the operation color of any slot is not for this converter's instruction family.
            ValueError: If the row has no slots with operations, if the instructions require all-needle racking that the row does not specify,
                or if an instruction cannot be added to the carriage pass (e.g., it does not match the rack or direction of the pass).
            KeyError: If the row is missing a required option line.
        """
        instructions_in_order = self._build_instructions()
        if len(instructions_in_order) == 0:
            raise ValueError("Cannot build a carriage pass from a row with no needle operations.")
        first_instruction: Any = instructions_in_order[0]  # Carriage_Pass overloads are per-family; the family is fixed by the subclass, so a cast is used here.
        carriage_pass = cast(Carriage_Pass[Pass_Instruction_Type], Carriage_Pass(first_instruction, self.rack, all_needle_rack=self.is_all_needle_rack))
        for instruction in instructions_in_order[1:]:
            added = carriage_pass.add_instruction(instruction, rack=self.rack, all_needle_rack=self.is_all_needle_rack)
            if not added:
                raise ValueError(f"Couldn't add {instruction} to {carriage_pass}")
        return carriage_pass

    def _build_instructions(self) -> list[Pass_Instruction_Type]:
        """Build the instructions of every slot in the order that the carriage pass executes them.

        Returns:
            list[Pass_Instruction_Type]: The instructions of the carriage pass in execution order.

        Raises:
            NotImplementedError: If the subclass does not implement :meth:`_build_instructions_of_slot`.
            TypeError: If the operation color of any slot is not for this converter's instruction family.
        """
        return [self._build_instructions_of_slot(s) for s in self._slots_in_operation_order]

    def get_execution_process(self, release_carrier: int | None = None) -> list[Rack_Instruction | Pause_Instruction | Hook_Instruction | Carriage_Pass[Pass_Instruction_Type]]:
        """Get the complete execution process for this carriage pass.

        Returns a list of instructions and carriage passes in the correct execution order, including rack instructions, pause instructions, hook instructions, and the main carriage pass operation.

        Args:
            release_carrier (int | None, optional): The current carrier on the yarn-inserting hook to release. Defaults to None.

        Returns:
            list[Rack_Instruction | Pause_Instruction | Hook_Instruction | Carriage_Pass[Pass_Instruction_Type]]: A list of knitout instructions and the carriage pass.

        Raises:
            KeyError: If the row is missing a required option line.
            NotImplementedError: If the subclass does not implement :meth:`_build_instructions_of_slot`.
            TypeError: If the operation color of any slot is not for this converter's instruction family.
            ValueError: If the rack or carriage pass cannot be built from the row (see :meth:`get_carriage_pass` and :attr:`rack`).
        """
        execution = [self.get_rack_instruction(), self.get_prior_pause(), self.get_carriage_pass()]
        return [e for e in execution if e is not None]

    def __repr__(self) -> str:
        """Return detailed string representation of the converter.

        Returns:
            str: String representation of the converter.
        """
        return str(self)

    def __str__(self) -> str:
        """Return string representation of the converter showing options and slots.

        Returns:
            str: String representation showing option settings and slot operations.
        """
        options = {o.name: v for o, v in self.left_option_line_settings.items()}
        options.update({o.name: v for o, v in self.right_option_line_settings.items()})
        slots = {s: o.name for s, o in self.slot_colors.items()}
        return f"{options}: {slots}"

    @staticmethod
    def get_slot_pattern(pixels: list[int], buffer: int) -> list[int]:
        """Get the needle pattern portion of a row of pixels.

        Args:
            pixels (list[int]): The pixel values representing a row of DAT file data.
            buffer (int): The buffer space between the option lines and the needle pattern.

        Returns:
            list[int]: The pixels of the needle pattern between the left and right option lines (excluding the buffers).
        """
        return pixels[(2 * OPTION_LINE_COUNT) + buffer : (-2 * OPTION_LINE_COUNT) - buffer]

    @staticmethod
    def get_stopping_slots(pattern: list[int]) -> tuple[int, int]:
        """Find the leftmost and rightmost slots with operations in a needle pattern.

        Args:
            pattern (list[int]): The pixels of the needle pattern portion of the carriage pass.

        Returns:
            tuple[int, int]: The left and right most slots of the pattern.

        Raises:
            ValueError: If the pattern does not contain two stopping marks.
        """
        left_most_slot = pattern.index(STOPPING_MARK) + 1
        right_most_slot = pattern.index(STOPPING_MARK, left_most_slot) - 1  # Note, only 2 stopping marks can exist in a pattern, so the next index after the left will be the right_most.
        return left_most_slot, right_most_slot

    @staticmethod
    def _read_left_options(pixels: list[int]) -> dict[Left_Option_Lines, int]:
        """Read the option values from the left option line portion of the pattern.

        Args:
            pixels (list[int]): The pixels of the carriage pass to process.

        Returns:
            dict[Left_Option_Lines, int]: The option line settings.

        Raises:
            ValueError: If an unknown left option is encountered with a non-zero option value.
        """
        options_before_direction = OPTION_LINE_COUNT - 1
        option_area_width = 2 * options_before_direction
        left_option_line_settings: dict[Left_Option_Lines, int] = {}
        for option_value, option in zip(pixels[0:option_area_width:2], pixels[1:option_area_width:2], strict=False):
            try:
                left_option_line_settings[Left_Option_Lines(option)] = option_value
            except ValueError as e:  # Option  is not a known option_line value.
                if option_value != 0:
                    raise ValueError(f"Cannot set option value of {option_value} for unknown left option {option}") from e
                else:
                    continue
        return left_option_line_settings

    @staticmethod
    def read_right_options(pixels: list[int]) -> dict[Right_Option_Lines, int]:
        """Read the option values from the right option line portion of the pattern.

        Args:
            pixels (list[int]): The pixels of the carriage pass to process.

        Returns:
            dict[Right_Option_Lines, int]: The option line settings.

        Raises:
            ValueError: If an unknown right option is encountered with a non-zero option value.
        """
        options_before_direction = OPTION_LINE_COUNT - 1
        option_area_width = -2 * options_before_direction
        right_option_line_settings: dict[Right_Option_Lines, int] = {}
        for option, option_value in zip(pixels[option_area_width::2], pixels[option_area_width + 1 :: 2], strict=False):
            try:
                right_option_line_settings[Right_Option_Lines(option)] = option_value
            except ValueError as e:  # Option  is not a known option_line value.
                if option_value != 0:
                    raise ValueError(f"Cannot set option value of {option_value} for unknown right option {option}") from e
                else:
                    continue
        return right_option_line_settings

    @staticmethod
    def needle_index_by_slot(slot: int) -> int:
        """

        Args:
            slot (int): The slot of the pixel's needle pattern to build a needle from.

        Returns:
            The needle index of the needle in the slot.

        Notes:
            Slots range from 1 up, but needles include a 0 index. The first index of a pattern may be the stopping mark.
        """
        return slot - 1
