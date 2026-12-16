# This file is part of ts_mtdomecom.
#
# Developed for the Vera C. Rubin Observatory Telescope and Site Systems.
# This product includes software developed by the LSST Project
# (https://www.lsst.org).
# See the COPYRIGHT file at the top-level directory of this distribution
# for details of code ownership.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

__all__ = [
    "BRAKES_ENGAGED_STATES",
    "CSCS_COMMANDS",
    "EL_COMMANDS",
    "IN_POSITION_STATES_DICT",
    "LOUVERS_COMMANDS",
    "MONCS_EVENT_NAMES",
    "POSITION_TOLERANCE",
    "POWER_MANAGEMENT_COMMANDS",
    "RAD_COMMANDS",
    "SHUTTER_COMMANDS",
    "STOP_EL",
    "STOP_FANS",
    "STOP_LOUVERS",
    "STOP_SHUTTER",
    "UNCONTROLLED_LLCS",
    "ZERO_VELOCITY_TOLERANCE",
    "CommandName",
    "InternalMotionState",
    "LlcName",
    "LlcNameDict",
    "MaxValueConfigType",
    "MaxValuesConfigType",
    "ResponseCode",
    "ScheduledCommand",
    "SlipRingState",
    "StopCommand",
    "ValidSimulationMode",
    "motion_state_translations",
]

import enum
import typing
from dataclasses import dataclass

from lsst.ts.xml.enums.MTDome import MotionState, OnOff, SubSystemId


class InternalMotionState(enum.IntEnum):
    """Internal Motion states.

    These get translated into IDL MotionState instances by the CSC.
    """

    STATIONARY = enum.auto()


# Dict holding translations from motion states, that the lower level
# controllers can have, to MotionState.
motion_state_translations = {InternalMotionState.STATIONARY.name: MotionState.STOPPED_BRAKED}


class CommandName(enum.StrEnum):
    """Command names."""

    CALIBRATE_EL = "calibrateEl"
    CLOSE_LOUVERS = "closeLouvers"
    CLOSE_SHUTTER = "closeShutter"
    CONFIG = "config"
    CRAWL_AZ = "crawlAz"
    CRAWL_EL = "crawlEl"
    EXIT_FAULT = "exitFault"
    EXIT_FAULT_AZ = "exitFaultAz"
    EXIT_FAULT_EL = "exitFaultEl"
    EXIT_FAULT_SHUTTER = "exitFaultShutter"
    EXIT_FAULT_LOUVERS = "exitFaultLouvers"
    EXIT_FAULT_THERMAL = "exitFaultThermal"
    FANS = "fans"
    GO_STATIONARY_AZ = "goStationaryAz"
    GO_STATIONARY_EL = "goStationaryEl"
    GO_STATIONARY_LOUVERS = "goStationaryLouvers"
    GO_STATIONARY_SHUTTER = "goStationaryShutter"
    HOME = "home"
    INFLATE = "inflate"
    MOVE_AZ = "moveAz"
    MOVE_EL = "moveEl"
    OPEN_SHUTTER = "openShutter"
    PARK = "park"
    PARK_LOUVERS = "parkLouvers"
    RESET_DRIVES_AZ = "resetDrivesAz"
    RESET_DRIVES_EL = "resetDrivesEl"
    RESET_DRIVES_LOUVERS = "resetDrivesLouvers"
    RESET_DRIVES_SHUTTER = "resetDrivesShutter"
    RESTORE = "restore"
    SET_DEGRADED_AZ = "setDegradedAz"
    SET_DEGRADED_EL = "setDegradedEl"
    SET_DEGRADED_LOUVERS = "setDegradedLouvers"
    SET_DEGRADED_SHUTTER = "setDegradedShutter"
    SET_DEGRADED_MONITORING = "setDegradedMonitoring"
    SET_DEGRADED_THERMAL = "setDegradedThermal"
    SET_LOUVERS = "setLouvers"
    SET_NORMAL_AZ = "setNormalAz"
    SET_NORMAL_EL = "setNormalEl"
    SET_NORMAL_LOUVERS = "setNormalLouvers"
    SET_NORMAL_SHUTTER = "setNormalShutter"
    SET_NORMAL_MONITORING = "setNormalMonitoring"
    SET_NORMAL_THERMAL = "setNormalThermal"
    SET_PHOTOCELL_SHUTTER = "setPhotocellShutter"
    SET_POWER_MANAGEMENT_MODE = "setPowerManagementMode"
    SET_TEMPERATURE = "setTemperature"
    SET_ZERO_AZ = "setZeroAz"
    STATUS_AMCS = "statusAMCS"
    STATUS_APSCS = "statusApSCS"
    STATUS_CBCS = "statusCBCS"
    STATUS_CSCS = "statusCSCS"
    STATUS_LCS = "statusLCS"
    STATUS_LLC = "statusLLC"
    STATUS_LWSCS = "statusLWSCS"
    STATUS_MONCS = "statusMonCS"
    STATUS_RAD = "statusRAD"
    STATUS_THCS = "statusThCS"
    STOP_AZ = "stopAz"
    STOP_EL = "stopEl"
    STOP_LOUVERS = "stopLouvers"
    STOP_SHUTTER = "stopShutter"
    UNPARK_LOUVERS = "unparkLouvers"


class LlcName(enum.StrEnum):
    """LLC names."""

    AMCS = "AMCS"
    APSCS = "ApSCS"
    CBCS = "CBCS"
    CSCS = "CSCS"
    LCS = "LCS"
    LLC = "LLC"
    LWSCS = "LWSCS"
    MONCS = "MonCS"
    OBC = "OBC"
    RAD = "RAD"
    THCS = "ThCS"


class ResponseCode(enum.IntEnum):
    """Response codes.

    The codes mean

        * 0, "OK", "Command received correctly and is being executed."
        * 1, "Not Connected", "The CSC is not connected to the fixed cRIO."
        * 2, "Unsupported", "A command was sent that is not supported by the
          lower level component, for instance park is sent to LCS or 'mooveAz'
          instead of 'moveAz' to AMCS."
        * 3, "Incorrect parameter(s)", "The command that was sent is supported
          by the lower level component but the parameters for the command are
          incorrect. This can mean not enough parameters, too many parameters
          or one or more parameters with the wrong name."
        * 4, "Incorrect source", "The current command source is not valid, e.g.
          a remote command arrives while the system is operated in local mode,
          like the push buttons for the Aperture Shutters."
        * 5, "Incorrect state", "The current command cannot be executed in
          current state, e.g. moveAz when the AMCS is in fault state."
        * 6, "Rotating part did not receive", "It was not possible to forward
          the command to the rotating part."
        * 7, "Rotating part did not reply", "The command was sent to the
          rotating part, but it did not send a reply before a timeout."
    """

    OK = 0
    NOT_CONNECTED = 1
    UNSUPPORTED = 2
    INCORRECT_PARAMETERS = 3
    INCORRECT_SOURCE = 4
    INCORRECT_STATE = 5
    ROTATING_PART_NOT_RECEIVED = 6
    ROTATING_PART_NOT_REPLIED = 7
    PHOTOCELLS_CODE = 3037


class SlipRingState(enum.IntEnum):
    BELOW_LOW_LIMIT = enum.auto()
    OVER_LOW_LIMIT = enum.auto()
    COOLING_DOWN = enum.auto()


class ValidSimulationMode(enum.IntEnum):
    """Valid values for the simulation_mode attribute of the CSC."""

    NORMAL_OPERATIONS = 0
    SIMULATION_WITH_MOCK_CONTROLLER = 1
    SIMULATION_WITHOUT_MOCK_CONTROLLER = 2


# Lower Level Component states for which the brake is or brakes are engaged.
BRAKES_ENGAGED_STATES = [
    MotionState.ERROR,
    MotionState.BRAKES_ENGAGED,
    MotionState.GO_STATIONARY,
    MotionState.DISABLING_MOTOR_POWER,
    MotionState.MOTOR_POWER_OFF,
    MotionState.ENABLING_MOTOR_POWER,
    MotionState.MOTOR_POWER_ON,
    MotionState.GO_NORMAL,
    MotionState.GO_DEGRADED,
    MotionState.DISENGAGING_BRAKES,
    MotionState.STOPPING_MOTOR_COOLING,
    MotionState.MOTOR_COOLING_OFF,
    MotionState.PARKED,
    MotionState.INFLATING,
    MotionState.INFLATED,
    MotionState.STOPPED_BRAKED,
    MotionState.DEFLATING,
    MotionState.DEFLATED,
    MotionState.STARTING_MOTOR_COOLING,
    MotionState.MOTOR_COOLING_ON,
    MotionState.UNDETERMINED,
    MotionState.LP_ENGAGING,
    MotionState.LP_ENGAGED,
    MotionState.CLOSED,
    MotionState.OPEN,
    MotionState.LP_DISENGAGING,
    MotionState.LP_DISENGAGED,
    MotionState.BRAKE_ENGAGED,
    MotionState.VERTICAL,
    MotionState.INCLINED,
]

# Commands of the Lower Level Components on the rotating part of the dome.
CSCS_COMMANDS = [CommandName.STATUS_CSCS]
EL_COMMANDS = [
    CommandName.CRAWL_EL,
    CommandName.EXIT_FAULT_EL,
    CommandName.GO_STATIONARY_EL,
    CommandName.MOVE_EL,
    CommandName.SET_DEGRADED_EL,
    CommandName.SET_NORMAL_EL,
    CommandName.STATUS_LWSCS,
    CommandName.STOP_EL,
]
LOUVERS_COMMANDS = [
    CommandName.CLOSE_LOUVERS,
    CommandName.EXIT_FAULT_LOUVERS,
    CommandName.GO_STATIONARY_LOUVERS,
    CommandName.SET_DEGRADED_LOUVERS,
    CommandName.SET_LOUVERS,
    CommandName.SET_NORMAL_LOUVERS,
    CommandName.STATUS_LCS,
    CommandName.STOP_LOUVERS,
]
RAD_COMMANDS = [CommandName.STATUS_RAD]
SHUTTER_COMMANDS = [
    CommandName.CLOSE_SHUTTER,
    CommandName.EXIT_FAULT_SHUTTER,
    CommandName.GO_STATIONARY_SHUTTER,
    CommandName.HOME,
    CommandName.OPEN_SHUTTER,
    CommandName.RESET_DRIVES_SHUTTER,
    CommandName.SET_DEGRADED_SHUTTER,
    CommandName.SET_NORMAL_SHUTTER,
    CommandName.STATUS_APSCS,
    CommandName.STOP_SHUTTER,
]

LlcNameDict = {getattr(SubSystemId, enum.name): enum.value for enum in LlcName}

# Custom types used for configurable maximum values.
MaxValueConfigType = dict[str, str | list[float]]
MaxValuesConfigType = list[MaxValueConfigType]

# Tolerances for the azimuth motion. The position tolerance is from LTS-97.
ZERO_VELOCITY_TOLERANCE = 1e-7  # deg /sec
POSITION_TOLERANCE = 0.25  # deg

# Commands under power management.
POWER_MANAGEMENT_COMMANDS = [
    CommandName.CLOSE_LOUVERS,
    CommandName.CLOSE_SHUTTER,
    CommandName.CRAWL_EL,
    CommandName.FANS,
    CommandName.HOME,
    CommandName.MOVE_EL,
    CommandName.OPEN_SHUTTER,
    CommandName.SET_LOUVERS,
]


@dataclass(order=True)
class ScheduledCommand:
    """Class representing a scheduled command.

    A command needs to be scheduled in case the power draw by it would cause
    the total power draw on the rotating part of the dome to exceed the
    threshold value defined in `CONTINUOUS_SLIP_RING_POWER_CAPACITY`.

    Parameters
    ----------
    command : `CommandName`
        The command that may need to be scheduled.
    params : `dict`[`str`, `typing.Any`]
        The parameters for the command. Defaults to None.
    """

    command: CommandName
    params: dict[str, typing.Any]


@dataclass
class StopCommand:
    """Class representing a command to stop an ongoing motion.

    An ongoing motion may need to be stopped if the subsystem, represented by
    the LlcName, draws power so that issuing a higher priority command would
    push the power draw over the slip ring limit.

    Parameters
    ----------
    scheduled_command : `ScheduledCommand`
        The command and its parameters that will stop the ongoing motion.
    llc_name : `LlcName`
        The name of the subsystem, or Lower Level Component, that the stop
        command is issued for. This name is used to check if the subsystem
        currently draws power so that issuing a higher priority command would
        push the power draw over the slip ring limit.
    """

    scheduled_command: ScheduledCommand
    llc_name: LlcName


# Stop commands.
STOP_EL = StopCommand(
    ScheduledCommand(command=CommandName.STOP_EL, params={}),
    LlcName.LWSCS,
)
STOP_FANS = StopCommand(
    ScheduledCommand(command=CommandName.FANS, params={"action": OnOff.OFF}),
    LlcName.AMCS,
)
STOP_LOUVERS = StopCommand(
    ScheduledCommand(command=CommandName.STOP_LOUVERS, params={}),
    LlcName.LCS,
)
STOP_SHUTTER = StopCommand(
    ScheduledCommand(command=CommandName.STOP_SHUTTER, params={}),
    LlcName.APSCS,
)

# These LLCs are not controlled by the cRIO.
UNCONTROLLED_LLCS = [LlcName.RAD, LlcName.CSCS, LlcName.OBC]

MONCS_EVENT_NAMES = {
    "interlocksAMCS": "Interlocks for the Azimuth Motion Control System.",
    "interlocksLWSCS": "Interlocks for the Light Wind Screen Control System.",
    "interlocksApSCS": "Interlocks for the Aperture Shutter Control System.",
    "interlocksLCS": "Interlocks for the Louvers Control System.",
    "interlocksOBC": "Interlocks for the Overhead Bridge Crane.",
    "interlocksRAD": "Interlocks for the Rear Access Door.",
    "interlocksCSCS": "Interlocks for the Calibration Screen Control System.",
    "interlocksLockingPins": "Interlocks for the Locking Pins.",
    "sensorsFixedPartLines24V": "Sensors for the 24V lines on the fixed part of the dome.",
    "sensorsFixedPartAlarms": "Sensors for the alarms of the fixed part of the dome.",
    "sensorsFixedPartSelectors": "Sensors for the selectors on the fixed part of the dome.",
    "sensorsFixedPartInflatableSeal": "Sensors for the inflatable seal on the fixed part of the dome.",
    "sensorsFixedPartValves": "Sensors for the valves on the fixed part of the dome.",
    "sensorsFixedPart": "Sensors for the fixed part of the dome that do not belong to the 24V lines, alarms, "
    "selectors, inflatable seal or valves.",
    "sensorsRotatingPartLines24V": "Sensors for the 24V lines on the rotating part of the dome.",
    "sensorsRotatingPartLockingPins": "Sensors for the locking pins on the rotating part of the dome.",
    "sensorsRotatingPartAlarms": "Sensors for the alarms on the rotating part of the dome.",
    "sensorsRotatingPartDoorsClosed": "Sensors for the doors on the rotating part of the dome.",
    "sensorsRotatingPartCabinetFan": "Sensors for the cabinet fan on the rotating part of the dome.",
    "sensorsRotatingPartLimitSwitches": "Sensors for the limit switches on the rotating part of the dome.",
    "sensorsRotatingPartSelectors": "Sensors for the selectors on the rotating part of the dome.",
    "sensorsRotatingPartEmergencyPushbuttons": "Sensors for the emergency push buttons on the rotating part "
    "of the dome.",
    "sensorsRotatingPartPowerAvailable": "Sensors for if power is available on the rotating part of the "
    "dome.",
    "sensorsRotatingPartHatches": "Sensors for the hatches on the rotating part of the dome.",
    "sensorsRotatingPartPhotocells": "Sensors for the photo cells on the rotating part of the dome.",
    "sensorsRotatingPartLightCurtain": "Sensors for the light curtain on the rotating part of the dome.",
    "sensorsRotatingPartOBC": "Sensors for the overhead bridge crane on the rotating part of the dome.",
    "sensorsRotatingPartAxialFans": "Sensors for the axian fans on the rotating part of the dome.",
    "sensorsRotatingPartLights": "Sensors for the lights on the rotating part of the dome.",
    "sensorsRotatingPartHeatingCables": "Sensors for the heating cables on the rotating part of the dome.",
    "sensorsRotatingPartBrakes": "Sensors for the brakes on the rotating part of the dome.",
}

# The MotionStates for which each subsystem should report in_position as
# described in the EIE state machine document.
IN_POSITION_STATES_DICT = {
    LlcName.AMCS: [
        MotionState.STOPPED,
        MotionState.STOPPED_BRAKED,
        MotionState.CRAWLING,
        MotionState.PARKED,
        MotionState.ENGAGING_BRAKES,
        MotionState.BRAKES_ENGAGED,
        MotionState.GO_STATIONARY,
        MotionState.DISABLING_MOTOR_POWER,
        MotionState.MOTOR_POWER_OFF,
        MotionState.STOPPING_MOTOR_COOLING,
        MotionState.MOTOR_COOLING_OFF,
        MotionState.INFLATING,
        MotionState.INFLATED,
    ],
    LlcName.APSCS: [
        MotionState.STOPPED,
        MotionState.STOPPED_BRAKED,
        MotionState.CLOSED,
        MotionState.OPEN,
        MotionState.ENGAGING_BRAKES,
        MotionState.BRAKES_ENGAGED,
        MotionState.GO_STATIONARY,
        MotionState.LP_ENGAGING,
        MotionState.LP_ENGAGED,
        MotionState.DISABLING_MOTOR_POWER,
        MotionState.MOTOR_POWER_OFF,
    ],
    LlcName.CSCS: [
        MotionState.INCLINED,
        MotionState.VERTICAL,
        MotionState.STOPPED,
        MotionState.STOPPED_BRAKED,
        MotionState.ENGAGING_BRAKE,
        MotionState.BRAKE_ENGAGED,
        MotionState.GO_STATIONARY,
        MotionState.DISABLING_MOTOR_POWER,
        MotionState.MOTOR_POWER_OFF,
    ],
    LlcName.LCS: [
        MotionState.STOPPED,
        MotionState.STOPPED_BRAKED,
        MotionState.PARKED,
        MotionState.CLOSED,
        MotionState.OPEN,
        MotionState.DISABLED,
        MotionState.ENGAGING_BRAKES,
        MotionState.BRAKES_ENGAGED,
        MotionState.GO_STATIONARY,
        MotionState.DISABLING_MOTOR_POWER,
        MotionState.MOTOR_POWER_OFF,
    ],
    LlcName.LWSCS: [
        MotionState.STOPPED,
        MotionState.STOPPED_BRAKED,
        MotionState.CRAWLING,
        MotionState.ENGAGING_BRAKES,
        MotionState.BRAKES_ENGAGED,
        MotionState.GO_STATIONARY,
        MotionState.DISABLING_MOTOR_POWER,
        MotionState.MOTOR_POWER_OFF,
    ],
    LlcName.RAD: [
        MotionState.CLOSED,
        MotionState.OPEN,
        MotionState.STOPPED,
        MotionState.STOPPED_BRAKED,
        MotionState.ENGAGING_BRAKE,
        MotionState.BRAKE_ENGAGED,
        MotionState.GO_STATIONARY,
        MotionState.LP_ENGAGING,
        MotionState.LP_ENGAGED,
        MotionState.DISABLING_MOTOR_POWER,
        MotionState.MOTOR_POWER_OFF,
    ],
}
