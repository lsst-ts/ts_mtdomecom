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

import asyncio
import contextlib
import logging
import math
import pathlib
import types
import typing
import unittest
from unittest.mock import patch

import numpy as np
import pytest
import yaml

from lsst.ts import mtdomecom, utils
from lsst.ts.xml.enums.MTDome import (
    MotionState,
    OnOff,
    OpenClose,
    OperationalMode,
    PowerManagementMode,
    SubSystemId,
)

CONFIG_DIR = pathlib.Path(__file__).parent / "data"


class MTDomeComTestCase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.command_id = -1
        self.data: dict | None = None
        self.log = logging.getLogger("MTDomeComTestCase")
        self.telemetry_callbacks: dict[mtdomecom.LlcName, typing.Any] = {}
        self.start_periodic_tasks = False
        self.communication_error = False

    @contextlib.asynccontextmanager
    async def create_mtdomecom(self) -> typing.AsyncGenerator[None, None]:
        async with mtdomecom.MTDomeCom(
            log=self.log,
            config=types.SimpleNamespace(),
            config_dir=CONFIG_DIR,
            simulation_mode=mtdomecom.ValidSimulationMode.SIMULATION_WITH_MOCK_CONTROLLER,
            telemetry_callbacks=self.telemetry_callbacks,
            start_periodic_tasks=self.start_periodic_tasks,
            communication_error=self.communication_error,
        ) as self.mtdomecom_com:
            assert len(self.mtdomecom_com.telemetry_callbacks) == len(self.telemetry_callbacks)

            with open(CONFIG_DIR / "louvers_enabled.yaml") as config_file:  # type: ignore
                config_data = yaml.safe_load(config_file)
                assert len(config_data["louvers_enabled"]) == len(self.mtdomecom_com.louvers_enabled)

            yield

    async def asyncTearDown(self) -> None:
        assert await self.mtdomecom_com.has_non_status_command() is False

    async def test_update_status_of_non_status_command(self) -> None:
        async with self.create_mtdomecom():
            await self.mtdomecom_com.update_status_of_non_status_command(True)
            assert await self.mtdomecom_com.has_non_status_command() is True

            await self.mtdomecom_com.update_status_of_non_status_command(False)
            assert await self.mtdomecom_com.has_non_status_command() is False

    async def test_move_az(self) -> None:
        async with self.create_mtdomecom():
            exp_position = 329.0
            exp_velocity = 0.5
            await self.mtdomecom_com.move_az(position=exp_position, velocity=exp_velocity)
            assert math.isclose(
                self.mtdomecom_com.mock_ctrl.amcs.position_commanded,
                math.radians(
                    utils.angle_wrap_nonnegative(exp_position + mtdomecom.DOME_AZIMUTH_OFFSET).degree
                ),
            )
            assert math.isclose(
                self.mtdomecom_com.mock_ctrl.amcs.crawl_velocity,
                math.radians(exp_velocity),
            )

            # Repeat to ensure that the command is not rejected because
            # velocity!=0.0.
            await self.mtdomecom_com.move_az(position=exp_position, velocity=exp_velocity)

            # Setting the velocity to 0.0 should work as well.
            exp_position = 329.0
            exp_velocity = 0.0
            await self.mtdomecom_com.move_az(position=exp_position, velocity=exp_velocity)

            # Repeat because the command should not be rejected.
            await self.mtdomecom_com.move_az(position=exp_position, velocity=exp_velocity)

            # Now reject the command. The first time it will pass because
            # MTDomeCom has not yet tracked the previous commands.
            self.mtdomecom_com.reject_small_azimuth_motions = True
            await self.mtdomecom_com.move_az(position=exp_position, velocity=exp_velocity)
            with pytest.raises(ValueError):
                await self.mtdomecom_com.move_az(position=exp_position, velocity=exp_velocity)

    async def test_move_el(self) -> None:
        async with self.create_mtdomecom():
            exp_position = 29.0
            await self.mtdomecom_com.move_el(position=exp_position)
            assert math.isclose(
                self.mtdomecom_com.mock_ctrl.lwscs.position_commanded,
                math.radians(exp_position),
            )

    async def test_stop_az(self) -> None:
        async with self.create_mtdomecom():
            assert self.mtdomecom_com.mock_ctrl.amcs.start_state != MotionState.GO_STATIONARY.name
            assert self.mtdomecom_com.mock_ctrl.amcs.target_state != MotionState.STOPPED.name
            await self.mtdomecom_com.stop_az(engage_brakes=False)
            assert self.mtdomecom_com.mock_ctrl.amcs.start_state != MotionState.GO_STATIONARY.name
            assert self.mtdomecom_com.mock_ctrl.amcs.target_state == MotionState.STOPPED.name
            await self.mtdomecom_com.stop_az(engage_brakes=True)
            assert self.mtdomecom_com.mock_ctrl.amcs.start_state == MotionState.GO_STATIONARY.name
            assert self.mtdomecom_com.mock_ctrl.amcs.target_state == MotionState.STOPPED.name

    async def test_stop_el(self) -> None:
        async with self.create_mtdomecom():
            assert self.mtdomecom_com.mock_ctrl.lwscs.target_state != MotionState.STOPPED.name
            await self.mtdomecom_com.stop_el(engage_brakes=False)
            assert self.mtdomecom_com.mock_ctrl.lwscs.target_state == MotionState.STOPPED.name
            await self.mtdomecom_com.stop_el(engage_brakes=True)
            assert (
                self.mtdomecom_com.mock_ctrl.lwscs.target_state
                == mtdomecom.InternalMotionState.STATIONARY.name
            )

    async def test_calibrate_el(self) -> None:
        async with self.create_mtdomecom():
            assert self.mtdomecom_com.mock_ctrl.lwscs.target_state != MotionState.STOPPED.name
            await self.mtdomecom_com.calibrate_el()
            assert (
                self.mtdomecom_com.mock_ctrl.lwscs.target_state
                == mtdomecom.InternalMotionState.STATIONARY.name
            )

    async def test_stop_louvers(self) -> None:
        async with self.create_mtdomecom():
            for i in range(mtdomecom.LCS_NUM_LOUVERS):
                assert self.mtdomecom_com.mock_ctrl.lcs.target_state[i] != MotionState.STOPPED.name
            await self.mtdomecom_com.stop_louvers(engage_brakes=False)
            for i in range(mtdomecom.LCS_NUM_LOUVERS):
                assert self.mtdomecom_com.mock_ctrl.lcs.target_state[i] == MotionState.STOPPED.name
            await self.mtdomecom_com.stop_louvers(engage_brakes=True)
            for i in range(mtdomecom.LCS_NUM_LOUVERS):
                assert (
                    self.mtdomecom_com.mock_ctrl.lcs.target_state[i]
                    == mtdomecom.InternalMotionState.STATIONARY.name
                )

    async def test_crawl_az(self) -> None:
        async with self.create_mtdomecom():
            exp_velocity = 0.5
            await self.mtdomecom_com.crawl_az(velocity=exp_velocity)
            assert math.isclose(
                self.mtdomecom_com.mock_ctrl.amcs.crawl_velocity,
                math.radians(exp_velocity),
            )

    async def test_crawl_el(self) -> None:
        async with self.create_mtdomecom():
            exp_velocity = 0.5
            await self.mtdomecom_com.crawl_el(velocity=exp_velocity)
            assert math.isclose(
                self.mtdomecom_com.mock_ctrl.lwscs.crawl_velocity,
                math.radians(exp_velocity),
            )

    async def test_set_louvers(self) -> None:
        self.telemetry_callbacks = {mtdomecom.LlcName.LCS: self.handle_llc_status}
        async with self.create_mtdomecom():
            exp_position = [10.0, 12.0] + [-1.0] * (mtdomecom.LCS_NUM_LOUVERS - 2)
            await self.mtdomecom_com.status_lcs()
            await self.mtdomecom_com.set_louvers(position=exp_position)
            assert self.mtdomecom_com.louvers_last_commanded_positions == exp_position
            for i in range(2):
                assert math.isclose(
                    self.mtdomecom_com.mock_ctrl.lcs.position_commanded[i],
                    exp_position[i],
                )
                assert self.mtdomecom_com.louvers_parked[i] is False
            for i in range(2, mtdomecom.LCS_NUM_LOUVERS):
                assert math.isclose(self.mtdomecom_com.mock_ctrl.lcs.position_commanded[i], 0.0)
                assert self.mtdomecom_com.louvers_parked[i] is False

            await self.mtdomecom_com.status_lcs()
            await self.mtdomecom_com.set_louvers(position=exp_position)
            assert self.mtdomecom_com.louvers_last_commanded_positions == [-1.0] * mtdomecom.LCS_NUM_LOUVERS

    async def test_park_unpark_louvers(self) -> None:
        self.telemetry_callbacks = {mtdomecom.LlcName.LCS: self.handle_llc_status}
        async with self.create_mtdomecom():
            # Park three louvers.
            exp_position = [10.0, 12.0, 20.0] + [-1.0] * (mtdomecom.LCS_NUM_LOUVERS - 3)
            await self.mtdomecom_com.status_lcs()
            await self.mtdomecom_com.set_louvers(position=exp_position, park=True)
            assert self.mtdomecom_com.louvers_last_commanded_positions == exp_position
            for i in range(3):
                assert math.isclose(
                    self.mtdomecom_com.mock_ctrl.lcs.position_commanded[i],
                    exp_position[i],
                )
                assert self.mtdomecom_com.louvers_parked[i] is True
            for i in range(3, mtdomecom.LCS_NUM_LOUVERS):
                assert math.isclose(self.mtdomecom_com.mock_ctrl.lcs.position_commanded[i], 0.0)
                assert self.mtdomecom_com.louvers_parked[i] is False
            await self.mtdomecom_com.status_lcs()

            # Park two louvers and verify that the thirs remains parked.
            exp_position = [10.0, 12.0] + [-1.0] * (mtdomecom.LCS_NUM_LOUVERS - 2)
            await self.mtdomecom_com.status_lcs()
            await self.mtdomecom_com.set_louvers(position=exp_position, park=True)
            assert self.mtdomecom_com.louvers_last_commanded_positions == [-1.0] * mtdomecom.LCS_NUM_LOUVERS
            for i in range(3):
                assert self.mtdomecom_com.louvers_parked[i] is True
            for i in range(3, mtdomecom.LCS_NUM_LOUVERS):
                assert self.mtdomecom_com.louvers_parked[i] is False

            # Unpark two louvers and verify that the third remains parked.
            exp_unpark = [True, True] + [False] * (mtdomecom.LCS_NUM_LOUVERS - 2)
            await self.mtdomecom_com.status_lcs()
            await self.mtdomecom_com.unpark_louvers(unpark=exp_unpark)
            for i in range(2):
                assert self.mtdomecom_com.louvers_parked[i] is False
            assert self.mtdomecom_com.louvers_parked[2] is True
            for i in range(3, mtdomecom.LCS_NUM_LOUVERS):
                assert self.mtdomecom_com.louvers_parked[i] is False

    async def test_close_louvers(self) -> None:
        async with self.create_mtdomecom():
            self.mtdomecom_com.mock_ctrl.lcs.position_actual = [10.0, 12.0] + [0.0] * (
                mtdomecom.LCS_NUM_LOUVERS - 2
            )
            for i in range(mtdomecom.LCS_NUM_LOUVERS):
                assert (
                    self.mtdomecom_com.mock_ctrl.lcs.start_state[i]
                    == mtdomecom.InternalMotionState.STATIONARY.name
                )
            await self.mtdomecom_com.close_louvers()
            for i in range(2):
                assert self.mtdomecom_com.mock_ctrl.lcs.start_state[i] == MotionState.CLOSING.name
            for i in range(mtdomecom.LCS_NUM_LOUVERS - 2):
                assert (
                    self.mtdomecom_com.mock_ctrl.lcs.start_state[i + 2]
                    == mtdomecom.InternalMotionState.STATIONARY.name
                )

    async def test_open_shutter(self) -> None:
        async with self.create_mtdomecom():
            for i in range(mtdomecom.APSCS_NUM_SHUTTERS):
                assert self.mtdomecom_com.mock_ctrl.apscs.target_state[i] == MotionState.CLOSED.name
            await self.mtdomecom_com.open_shutter()
            assert (
                self.mtdomecom_com.mock_ctrl.apscs.target_state
                == [MotionState.OPEN.name] * mtdomecom.APSCS_NUM_SHUTTERS
            )

    async def test_close_shutter(self) -> None:
        async with self.create_mtdomecom():
            self.mtdomecom_com.mock_ctrl.apscs.position_actual = [100.0] * mtdomecom.APSCS_NUM_SHUTTERS
            await self.mtdomecom_com.close_shutter()
            assert (
                self.mtdomecom_com.mock_ctrl.apscs.target_state
                == [MotionState.CLOSED.name] * mtdomecom.APSCS_NUM_SHUTTERS
            )

    async def test_correct_shutter_position(self) -> None:
        self.telemetry_callbacks = {mtdomecom.LlcName.APSCS: self.handle_llc_status}
        async with self.create_mtdomecom():
            self.mtdomecom_com.last_seen_shutter_positions = [100.0] * mtdomecom.APSCS_NUM_SHUTTERS
            self.mtdomecom_com.mock_ctrl.apscs.position_actual = np.full(
                mtdomecom.APSCS_NUM_SHUTTERS, -50.0, dtype=float
            )

            await self.mtdomecom_com.request_llc_status(mtdomecom.LlcName.APSCS)
            assert self.llc_status["positionActual"] == [50.0, 50.0]

    async def test_park(self) -> None:
        async with self.create_mtdomecom():
            assert self.mtdomecom_com.mock_ctrl.amcs.start_state == MotionState.PARKED.name
            await self.mtdomecom_com.park()
            assert self.mtdomecom_com.mock_ctrl.amcs.start_state == MotionState.PARKING.name

    async def test_set_temperature(self) -> None:
        async with self.create_mtdomecom():
            assert math.isclose(self.mtdomecom_com.mock_ctrl.thcs.drive_temperature[0], 0.0)
            await self.mtdomecom_com.set_temperature(10.0)
            assert math.isclose(self.mtdomecom_com.mock_ctrl.thcs.drive_temperature[0], 10.0)

    async def test_exit_fault(self) -> None:
        async with self.create_mtdomecom():
            self.mtdomecom_com.mock_ctrl.amcs.drives_in_error_state[0] = True
            self.mtdomecom_com.mock_ctrl.amcs.current_state = MotionState.ERROR.name
            await self.mtdomecom_com.exit_fault(sub_system_ids=SubSystemId.AMCS)
            assert not self.mtdomecom_com.mock_ctrl.amcs.drives_in_error_state[0]
            assert (
                self.mtdomecom_com.mock_ctrl.amcs.current_state
                == mtdomecom.InternalMotionState.STATIONARY.name
            )

            self.mtdomecom_com.mock_ctrl.lwscs.drives_in_error_state[0] = True
            self.mtdomecom_com.mock_ctrl.lwscs.current_state = MotionState.ERROR.name
            await self.mtdomecom_com.exit_fault(sub_system_ids=SubSystemId.LWSCS)
            assert not self.mtdomecom_com.mock_ctrl.lwscs.drives_in_error_state[0]
            assert (
                self.mtdomecom_com.mock_ctrl.lwscs.current_state
                == mtdomecom.InternalMotionState.STATIONARY.name
            )

    async def test_set_operational_mode(self) -> None:
        async with self.create_mtdomecom():
            assert self.mtdomecom_com.mock_ctrl.amcs.operational_mode == OperationalMode.NORMAL
            await self.mtdomecom_com.set_operational_mode(
                OperationalMode.DEGRADED, sub_system_ids=SubSystemId.AMCS
            )
            assert self.mtdomecom_com.mock_ctrl.amcs.operational_mode == OperationalMode.DEGRADED

    async def test_reset_drives_az(self) -> None:
        async with self.create_mtdomecom():
            self.mtdomecom_com.mock_ctrl.amcs.drives_in_error_state[0] = True
            await self.mtdomecom_com.reset_drives_az(reset=[1, 1, 1, 1, 1])
            assert not self.mtdomecom_com.mock_ctrl.amcs.drives_in_error_state[0]

    async def test_reset_drives_shutter(self) -> None:
        async with self.create_mtdomecom():
            self.mtdomecom_com.mock_ctrl.apscs.drives_in_error_state[0][0] = True
            await self.mtdomecom_com.reset_drives_shutter(reset=[1, 1, 1, 1])
            assert not self.mtdomecom_com.mock_ctrl.apscs.drives_in_error_state[0][0]

    async def test_set_zero_az(self) -> None:
        async with self.create_mtdomecom():
            self.mtdomecom_com.mock_ctrl.amcs.start_position = 100.0
            await self.mtdomecom_com.set_zero_az()
            assert math.isclose(self.mtdomecom_com.mock_ctrl.amcs.start_position, 0.0)

    async def test_home(self) -> None:
        async with self.create_mtdomecom():
            self.mtdomecom_com.mock_ctrl.apscs.position_actual = [100.0] * mtdomecom.APSCS_NUM_SHUTTERS
            await self.mtdomecom_com.home(
                sub_system_ids=SubSystemId.APSCS,
                direction=[OpenClose.CLOSE, OpenClose.CLOSE],
            )
            assert (
                self.mtdomecom_com.mock_ctrl.apscs.target_state
                == [MotionState.CLOSED.name] * mtdomecom.APSCS_NUM_SHUTTERS
            )

    async def test_config_llcs(self) -> None:
        async with self.create_mtdomecom():
            assert math.isclose(
                self.mtdomecom_com.mock_ctrl.amcs.jmax,
                self.mtdomecom_com.mock_ctrl.amcs.amcs_limits.jmax,
            )
            system = mtdomecom.LlcName.AMCS
            settings = [
                {"target": "jmax", "setting": [1.0]},
                {"target": "amax", "setting": [0.5]},
                {"target": "vmax", "setting": [1.0]},
            ]
            await self.mtdomecom_com.config_llcs(system, settings)
            assert math.isclose(self.mtdomecom_com.mock_ctrl.amcs.jmax, math.radians(1.0))

    async def test_fans(self) -> None:
        async with self.create_mtdomecom():
            assert math.isclose(self.mtdomecom_com.mock_ctrl.amcs.fans_speed, 0.0)
            await self.mtdomecom_com.fans(speed=10.0)
            assert math.isclose(self.mtdomecom_com.mock_ctrl.amcs.fans_speed, 10.0)

    async def test_inflate(self) -> None:
        async with self.create_mtdomecom():
            assert self.mtdomecom_com.mock_ctrl.amcs.seal_inflated == OnOff.OFF
            await self.mtdomecom_com.inflate(action=OnOff.ON)
            assert self.mtdomecom_com.mock_ctrl.amcs.seal_inflated == OnOff.ON

    async def test_set_photocell_shutter(self) -> None:
        async with self.create_mtdomecom():
            assert self.mtdomecom_com.mock_ctrl.apscs.photocell_on == OnOff.ON
            await self.mtdomecom_com.set_photocell_shutter(action=OnOff.OFF)
            assert self.mtdomecom_com.mock_ctrl.apscs.photocell_on == OnOff.OFF

    async def test_set_power_management_mode(self) -> None:
        async with self.create_mtdomecom():
            assert self.mtdomecom_com.power_management_mode == PowerManagementMode.NO_POWER_MANAGEMENT
            await self.mtdomecom_com.set_power_management_mode(PowerManagementMode.EMERGENCY)
            assert self.mtdomecom_com.power_management_mode == PowerManagementMode.EMERGENCY

    async def test_all_periodic_tasks(self) -> None:
        self.telemetry_callbacks = {
            mtdomecom.LlcName.AMCS: self.handle_llc_status,
            mtdomecom.LlcName.APSCS: self.handle_llc_status,
            mtdomecom.LlcName.CBCS: self.handle_llc_status,
            mtdomecom.LlcName.CSCS: self.handle_llc_status,
            mtdomecom.LlcName.LCS: self.handle_llc_status,
            mtdomecom.LlcName.LLC: self.handle_llc_status,
            mtdomecom.LlcName.LWSCS: self.handle_llc_status,
            mtdomecom.LlcName.MONCS: self.handle_llc_status,
            mtdomecom.LlcName.RAD: self.handle_llc_status,
            mtdomecom.LlcName.THCS: self.handle_llc_status,
        }
        self.start_periodic_tasks = True
        async with self.create_mtdomecom():
            while len(self.mtdomecom_com.lower_level_status) < len(self.telemetry_callbacks):
                await asyncio.sleep(0.1)
            assert len(self.mtdomecom_com.lower_level_status) == len(self.telemetry_callbacks)
            assert len(self.mtdomecom_com.subsystem_states) == len(mtdomecom.IN_POSITION_STATES_DICT)

    async def test_request_llc_status(self) -> None:
        self.telemetry_callbacks = {mtdomecom.LlcName.AMCS: self.handle_llc_status}
        async with self.create_mtdomecom():
            await self.mtdomecom_com.request_llc_status(mtdomecom.LlcName.AMCS)
            assert self.llc_status is not None
            assert (
                self.llc_status["positionActual"]
                == utils.angle_wrap_nonnegative(
                    mtdomecom.AMCS_PARK_POSITION - mtdomecom.DOME_AZIMUTH_OFFSET
                ).degree
            )

    async def test_llc_status(self) -> None:
        self.telemetry_callbacks = {
            mtdomecom.LlcName.AMCS: self.handle_llc_status,
            mtdomecom.LlcName.APSCS: self.handle_llc_status,
            mtdomecom.LlcName.CBCS: self.handle_llc_status,
            mtdomecom.LlcName.CSCS: self.handle_llc_status,
            mtdomecom.LlcName.LCS: self.handle_llc_status,
            mtdomecom.LlcName.LWSCS: self.handle_llc_status,
            mtdomecom.LlcName.MONCS: self.handle_llc_status,
            mtdomecom.LlcName.RAD: self.handle_llc_status,
            mtdomecom.LlcName.THCS: self.handle_llc_status,
        }
        async with self.create_mtdomecom():
            assert len(self.mtdomecom_com.telemetry_callbacks) == len(self.telemetry_callbacks)

            await self.mtdomecom_com.status_amcs()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.AMCS]

            await self.mtdomecom_com.status_apscs()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.APSCS]

            await self.mtdomecom_com.status_cbcs()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.CBCS]

            await self.mtdomecom_com.status_cscs()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.CSCS]

            await self.mtdomecom_com.status_lcs()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.LCS]

            await self.mtdomecom_com.status_lwscs()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.LWSCS]

            await self.mtdomecom_com.status_moncs()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.MONCS]
            assert "interlocks" not in self.llc_status
            for evt_name in mtdomecom.MONCS_EVENT_NAMES:
                assert evt_name in self.llc_status

            await self.mtdomecom_com.status_rad()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.RAD]

            await self.mtdomecom_com.status_thcs()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.THCS]

    async def test_rotating_communication_error(self) -> None:
        self.telemetry_callbacks = {
            mtdomecom.LlcName.AMCS: self.handle_llc_status,
            mtdomecom.LlcName.APSCS: self.handle_llc_status,
            mtdomecom.LlcName.CBCS: self.handle_llc_status,
            mtdomecom.LlcName.CSCS: self.handle_llc_status,
            mtdomecom.LlcName.LCS: self.handle_llc_status,
            mtdomecom.LlcName.LWSCS: self.handle_llc_status,
            mtdomecom.LlcName.MONCS: self.handle_llc_status,
            mtdomecom.LlcName.RAD: self.handle_llc_status,
            mtdomecom.LlcName.THCS: self.handle_llc_status,
        }
        self.communication_error = True
        async with self.create_mtdomecom():
            # Not on the rotating part so should work.
            await self.mtdomecom_com.status_amcs()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.AMCS]

            # On the rotating part so should not work.
            await self.mtdomecom_com.status_apscs()
            assert mtdomecom.LlcName.APSCS not in self.mtdomecom_com.lower_level_status
            assert "command_name" in self.llc_status
            assert "exception" in self.llc_status
            assert "response_code" in self.llc_status
            assert self.llc_status["command_name"] == mtdomecom.CommandName.STATUS_APSCS
            assert self.llc_status["response_code"] == mtdomecom.ResponseCode.ROTATING_PART_NOT_RECEIVED

            with pytest.raises(ValueError) as ve:
                await self.mtdomecom_com.open_shutter()
            assert "was not received by the rotating part" in str(ve.value)

    async def test_fixed_communication_error(self) -> None:
        self.telemetry_callbacks = {mtdomecom.LlcName.AMCS: self.handle_llc_status}
        async with self.create_mtdomecom():
            # No communication error so should work.
            await self.mtdomecom_com.status_amcs()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.AMCS]

            # Communication error so should not work.
            self.mtdomecom_com.client.write_json = self.write_json

            await self.mtdomecom_com.status_amcs()

            assert "command_name" in self.llc_status
            assert "exception" in self.llc_status
            assert "response_code" in self.llc_status
            assert self.llc_status["command_name"] == mtdomecom.CommandName.STATUS_AMCS
            assert self.llc_status["response_code"] == mtdomecom.ResponseCode.NOT_CONNECTED

    async def write_json(self, data: typing.Any) -> None:
        """Method to mock a connection error."""
        raise ConnectionError()

    async def test_communication_error_fixed_part(self) -> None:
        self.telemetry_callbacks = {mtdomecom.LlcName.AMCS: self.handle_llc_status}
        async with self.create_mtdomecom():
            # No communication error so should work.
            await self.mtdomecom_com.status_amcs()
            assert self.llc_status == self.mtdomecom_com.lower_level_status[mtdomecom.LlcName.AMCS]

            await self.mtdomecom_com.mock_ctrl.close()

            # Communication error so should not work.
            await self.mtdomecom_com.status_amcs()
            assert "exception" in self.llc_status

    @patch("lsst.ts.mtdomecom.mtdome_com._TIMEOUT", 3.0)
    async def test_timeout_error(self) -> None:
        self.telemetry_callbacks = {
            mtdomecom.LlcName.AMCS: self.handle_llc_status,
            mtdomecom.LlcName.APSCS: self.handle_llc_status,
            mtdomecom.LlcName.CBCS: self.handle_llc_status,
            mtdomecom.LlcName.CSCS: self.handle_llc_status,
            mtdomecom.LlcName.LCS: self.handle_llc_status,
            mtdomecom.LlcName.LWSCS: self.handle_llc_status,
            mtdomecom.LlcName.MONCS: self.handle_llc_status,
            mtdomecom.LlcName.RAD: self.handle_llc_status,
            mtdomecom.LlcName.THCS: self.handle_llc_status,
        }
        async with self.create_mtdomecom():
            self.mtdomecom_com.mock_ctrl.timeout_error = True

            await self.mtdomecom_com.status_amcs()
            assert "exception" in self.llc_status

            with pytest.raises(TimeoutError):
                await self.mtdomecom_com.park()

    async def test_thermal_schema(self) -> None:
        self.telemetry_callbacks = {
            mtdomecom.LlcName.AMCS: self.handle_llc_status,
            mtdomecom.LlcName.THCS: self.handle_llc_status,
        }
        async with self.create_mtdomecom():
            await self.mtdomecom_com.status_amcs()
            amcs_status = self.llc_status
            await self.mtdomecom_com.status_thcs()
            thcs_status = self.llc_status
            assert "driveTemperature" not in amcs_status
            assert "temperature" not in thcs_status
            assert "driveTemperature" in thcs_status
            assert "motorCoilTemperature" in thcs_status
            assert "cabinetTemperature" in thcs_status

    async def handle_llc_status(self, status: dict[str, typing.Any]) -> None:
        self.llc_status = status

    async def test_missing_louvers_file(self) -> None:
        async with mtdomecom.MTDomeCom(
            log=self.log,
            config=types.SimpleNamespace(),
            config_dir=CONFIG_DIR / "missing",
            simulation_mode=mtdomecom.ValidSimulationMode.SIMULATION_WITH_MOCK_CONTROLLER,
        ) as self.mtdomecom_com:
            assert len(self.mtdomecom_com.telemetry_callbacks) == 0
            assert len(self.mtdomecom_com.louvers_enabled) == 0

    async def test_is_moveAz_same_as_current(self) -> None:
        async with mtdomecom.MTDomeCom(
            log=self.log,
            config=types.SimpleNamespace(),
            config_dir=CONFIG_DIR / "missing",
            simulation_mode=mtdomecom.ValidSimulationMode.SIMULATION_WITH_MOCK_CONTROLLER,
        ) as self.mtdomecom_com:
            self.mtdomecom_com.reject_small_azimuth_motions = True

            # The first call always returns False since the reference position
            # and velocity are initialized to math.nan.
            assert not self.mtdomecom_com.is_moveAz_same_as_current(
                position=360.0 - mtdomecom.DOME_AZIMUTH_OFFSET, velocity=0.0
            )
            assert self.mtdomecom_com.is_moveAz_same_as_current(
                position=360.0 - mtdomecom.DOME_AZIMUTH_OFFSET, velocity=0.0
            )
            assert self.mtdomecom_com.is_moveAz_same_as_current(
                position=360.0 - mtdomecom.DOME_AZIMUTH_OFFSET - 0.2, velocity=0.0
            )
            assert self.mtdomecom_com.is_moveAz_same_as_current(
                position=360.0 - mtdomecom.DOME_AZIMUTH_OFFSET,
                velocity=mtdomecom.ZERO_VELOCITY_TOLERANCE / 10.0,
            )
            for position, velocity in [
                (360.0 - mtdomecom.DOME_AZIMUTH_OFFSET, 0.1),
                (360.0 - mtdomecom.DOME_AZIMUTH_OFFSET - 0.3, 0.0),
                (
                    360.0 - mtdomecom.DOME_AZIMUTH_OFFSET,
                    mtdomecom.ZERO_VELOCITY_TOLERANCE * 10.0,
                ),
                (0.0, 0.0),
                (0.0, 0.1),
            ]:
                assert not self.mtdomecom_com.is_moveAz_same_as_current(position=position, velocity=velocity)

    async def verify_subsystem_state(
        self,
        llc_name: mtdomecom.LlcName,
        expected_motion_state: MotionState,
        expected_in_position: bool | list[bool],
    ) -> None:
        await self.mtdomecom_com.request_llc_status(llc_name)
        amcs_state = self.mtdomecom_com.subsystem_states[llc_name]
        assert amcs_state.motion_state == expected_motion_state
        assert amcs_state.in_position == expected_in_position

    async def test_az_state_machine(self) -> None:
        self.telemetry_callbacks = {mtdomecom.LlcName.AMCS: self.handle_llc_status}
        async with self.create_mtdomecom():
            exp_position = 329.0
            exp_velocity = 0.0
            await self.mtdomecom_com.move_az(position=exp_position, velocity=exp_velocity)
            assert math.isclose(
                self.mtdomecom_com.mock_ctrl.amcs.position_commanded,
                math.radians(
                    utils.angle_wrap_nonnegative(exp_position + mtdomecom.DOME_AZIMUTH_OFFSET).degree
                ),
            )
            assert math.isclose(
                self.mtdomecom_com.mock_ctrl.amcs.crawl_velocity,
                math.radians(exp_velocity),
            )

            assert len(self.mtdomecom_com.subsystem_states) == 0
            await self.verify_subsystem_state(mtdomecom.LlcName.AMCS, MotionState.DEFLATING, False)

            for expected_motion_state in [
                MotionState.DEFLATED,
                MotionState.STARTING_MOTOR_COOLING,
                MotionState.MOTOR_COOLING_ON,
                MotionState.ENABLING_MOTOR_POWER,
                MotionState.MOTOR_POWER_ON,
                MotionState.GO_NORMAL,
                MotionState.DISENGAGING_BRAKES,
                MotionState.BRAKES_DISENGAGED,
            ]:
                await self.verify_subsystem_state(mtdomecom.LlcName.AMCS, expected_motion_state, False)

            await self.verify_subsystem_state(mtdomecom.LlcName.AMCS, MotionState.MOVING, False)

            await self.mtdomecom_com.stop_az(engage_brakes=True)

            for expected_motion_state in [
                MotionState.STOPPED,
                MotionState.ENGAGING_BRAKES,
                MotionState.BRAKES_ENGAGED,
                MotionState.GO_STATIONARY,
                MotionState.DISABLING_MOTOR_POWER,
                MotionState.MOTOR_POWER_OFF,
                MotionState.STOPPING_MOTOR_COOLING,
                MotionState.MOTOR_COOLING_OFF,
                MotionState.STOPPED_BRAKED,
            ]:
                await self.verify_subsystem_state(mtdomecom.LlcName.AMCS, expected_motion_state, True)

    async def test_el_state_machine(self) -> None:
        self.telemetry_callbacks = {mtdomecom.LlcName.LWSCS: self.handle_llc_status}
        async with self.create_mtdomecom():
            await self.mtdomecom_com.move_el(position=20.0)

            for expected_motion_state in [
                MotionState.ENABLING_MOTOR_POWER,
                MotionState.MOTOR_POWER_ON,
                MotionState.GO_NORMAL,
                MotionState.DISENGAGING_BRAKES,
                MotionState.BRAKES_DISENGAGED,
                MotionState.MOVING,
            ]:
                await self.verify_subsystem_state(mtdomecom.LlcName.LWSCS, expected_motion_state, False)

            await self.mtdomecom_com.stop_el(engage_brakes=True)

            await self.verify_subsystem_state(mtdomecom.LlcName.LWSCS, MotionState.STOPPING, False)

            for expected_motion_state in [
                MotionState.STOPPED,
                MotionState.ENGAGING_BRAKES,
                MotionState.BRAKES_ENGAGED,
                MotionState.GO_STATIONARY,
                MotionState.DISABLING_MOTOR_POWER,
                MotionState.MOTOR_POWER_OFF,
                MotionState.STOPPED_BRAKED,
            ]:
                await self.verify_subsystem_state(mtdomecom.LlcName.LWSCS, expected_motion_state, True)

    async def test_louvers_state_machine(self) -> None:
        self.telemetry_callbacks = {mtdomecom.LlcName.LCS: self.handle_llc_status}

        for park in [False, True]:
            with self.subTest(park=park):
                expected_motion_states = [
                    MotionState.STOPPED,
                    MotionState.ENGAGING_BRAKES,
                    MotionState.BRAKES_ENGAGED,
                    MotionState.GO_STATIONARY,
                    MotionState.DISABLING_MOTOR_POWER,
                    MotionState.MOTOR_POWER_OFF,
                    MotionState.STOPPED_BRAKED,
                ]
                if park:
                    expected_motion_states.remove(MotionState.STOPPED_BRAKED)
                    expected_motion_states.append(MotionState.PARKED)

                async with self.create_mtdomecom():
                    await self.mtdomecom_com.set_louvers(
                        position=[100.0] * mtdomecom.LCS_NUM_LOUVERS, park=park
                    )

                    for expected_motion_state in [
                        MotionState.ENABLING_MOTOR_POWER,
                        MotionState.MOTOR_POWER_ON,
                        MotionState.GO_NORMAL,
                        MotionState.DISENGAGING_BRAKES,
                        MotionState.BRAKES_DISENGAGED,
                        MotionState.MOVING,
                    ]:
                        await self.verify_subsystem_state(
                            mtdomecom.LlcName.LCS,
                            [expected_motion_state] * mtdomecom.LCS_NUM_LOUVERS,
                            [False] * mtdomecom.LCS_NUM_LOUVERS,
                        )

                    await self.mtdomecom_com.stop_louvers(engage_brakes=True)

                    await self.verify_subsystem_state(
                        mtdomecom.LlcName.LCS,
                        [MotionState.STOPPING] * mtdomecom.LCS_NUM_LOUVERS,
                        [False] * mtdomecom.LCS_NUM_LOUVERS,
                    )

                    for expected_motion_state in expected_motion_states:
                        await self.verify_subsystem_state(
                            mtdomecom.LlcName.LCS,
                            [expected_motion_state] * mtdomecom.LCS_NUM_LOUVERS,
                            [True] * mtdomecom.LCS_NUM_LOUVERS,
                        )

    async def test_shutter_state_machine(self) -> None:
        self.telemetry_callbacks = {mtdomecom.LlcName.APSCS: self.handle_llc_status}
        async with self.create_mtdomecom():
            await self.mtdomecom_com.open_shutter()

            for expected_motion_state in [
                MotionState.LP_DISENGAGING,
                MotionState.LP_DISENGAGED,
                MotionState.ENABLING_MOTOR_POWER,
                MotionState.MOTOR_POWER_ON,
                MotionState.GO_NORMAL,
                MotionState.DISENGAGING_BRAKES,
                MotionState.BRAKES_DISENGAGED,
                MotionState.OPENING,
            ]:
                await self.verify_subsystem_state(
                    mtdomecom.LlcName.APSCS,
                    [expected_motion_state] * mtdomecom.APSCS_NUM_SHUTTERS,
                    [False] * mtdomecom.APSCS_NUM_SHUTTERS,
                )

            await self.mtdomecom_com.stop_shutter(engage_brakes=True)

            await self.verify_subsystem_state(
                mtdomecom.LlcName.APSCS,
                [MotionState.STOPPING] * mtdomecom.APSCS_NUM_SHUTTERS,
                [False] * mtdomecom.APSCS_NUM_SHUTTERS,
            )

            for expected_motion_state in [
                MotionState.STOPPED,
                MotionState.ENGAGING_BRAKES,
                MotionState.BRAKES_ENGAGED,
                MotionState.GO_STATIONARY,
                MotionState.DISABLING_MOTOR_POWER,
                MotionState.MOTOR_POWER_OFF,
                MotionState.STOPPED_BRAKED,
            ]:
                await self.verify_subsystem_state(
                    mtdomecom.LlcName.APSCS,
                    [expected_motion_state] * mtdomecom.APSCS_NUM_SHUTTERS,
                    [True] * mtdomecom.APSCS_NUM_SHUTTERS,
                )
