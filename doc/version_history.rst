.. py:currentmodule:: lsst.ts.mtdomecom

.. _lsst.ts.mtdomecom.version_history:

###############
Version History
###############

.. towncrier release notes start

v0.10.0 (2026-12-18)
====================

New Features
------------

- Prevented repeating currently commanded louver positions. (`SSW-3314 <https://rubinobs.atlassian.net//browse/SSW-3314>`_)
- Added support for parking and unparking the louvers. (`SSW-3314 <https://rubinobs.atlassian.net//browse/SSW-3314>`_)


Performance Enhancement
-----------------------

- Improved handling of the MTDomeCom constructor parameters in the MTDomeCom unit test. (`SSW-3314 <https://rubinobs.atlassian.net//browse/SSW-3314>`_)


Other Changes and Additions
---------------------------

- Added pytest asyncio_default_fixture_loop_scope to pyproject.toml. (`SSW-3314 <https://rubinobs.atlassian.net//browse/SSW-3314>`_)


v0.9.0 (2026-12-10)
===================

New Features
------------

- Added logic to keep track of the MotionState and InPosition of subsystems in MTDomeCom. (`SSW-3261 <https://rubinobs.atlassian.net//browse/SSW-3261>`_)


Bug Fixes
---------

- Made sure that the inflate command works in AmcsStatus. (`SSW-3261 <https://rubinobs.atlassian.net//browse/SSW-3261>`_)
- Fixed the state machine in LcsStatus. (`SSW-3261 <https://rubinobs.atlassian.net//browse/SSW-3261>`_)
- Fixed the state machine in LwscsStatus. (`SSW-3261 <https://rubinobs.atlassian.net//browse/SSW-3261>`_)


Documentation
-------------

- Improved the lower level states documentation. (`SSW-3261 <https://rubinobs.atlassian.net//browse/SSW-3261>`_)


Other Changes and Additions
---------------------------

- Removed backward compatibility with XML 28.0.1. (`SSW-2451 <https://rubinobs.atlassian.net//browse/SSW-2451>`_)


v0.8.3 (2026-10-20)
===================

Performance Enhancement
-----------------------

- Added a workaround for the old format MonCS telemetry. (`SSW-3086 <https://rubinobs.atlassian.net//browse/SSW-3086>`_)


v0.8.2 (2026-10-01)
===================

Bug Fixes
---------

- Fixed the conda uploads. (`SSW-3010 <https://rubinobs.atlassian.net//browse/SSW-3010>`_)


v0.8.1 (2026-10-01)
===================

Bug Fixes
---------

- Made sure that the ApSCS status message correctly reflects the photocell status. (`OSW-2822 <https://rubinobs.atlassian.net//browse/OSW-2822>`_)
- Fixed a typo in the statusMonCS telemetry JSON schema. (`SSW-3009 <https://rubinobs.atlassian.net//browse/SSW-3009>`_)


Performance Enhancement
-----------------------

- Removed unused attribute and related imports. (`OSW-2822 <https://rubinobs.atlassian.net//browse/OSW-2822>`_)


Other Changes and Additions
---------------------------

- Added documentation describing where local boxes and some sensors are on the inside of the MTDome. (`OSW-2822 <https://rubinobs.atlassian.net//browse/OSW-2822>`_)
- Updated all Python license headers. (`OSW-2863 <https://rubinobs.atlassian.net//browse/OSW-2863>`_)


v0.8.0 (2026-08-06)
===================

New Features
------------

- Added support for the updated MonCS telemetry schema to the simulator. (`OSW-2706 <https://rubinobs.atlassian.net//browse/OSW-2706>`_)
- Added support for the setPhotocellShutter command to the simulator. (`OSW-2706 <https://rubinobs.atlassian.net//browse/OSW-2706>`_)


Performance Enhancement
-----------------------

- Started using the LlcName enum instead of hardcoded names when loading JSON schemas. (`OSW-2706 <https://rubinobs.atlassian.net//browse/OSW-2706>`_)


v0.7.1 (2026-07-21)
===================

Performance Enhancement
-----------------------

- Moved code correcting incorrect shutter positions from ts_mtdome to ts_mtdomecom. (`OSW-2707 <https://rubinobs.atlassian.net//browse/OSW-2707>`_)


v0.7.0 (2026-07-20)
===================

Performance Enhancement
-----------------------

- Improved the aperture shutter simulator state machine.
  This now also takes losing the motor positions because of powering off the motors into account. (`OSW-2678 <https://rubinobs.atlassian.net//browse/OSW-2678>`_)


v0.6.0 (2026-04-16)
===================

New Features
------------

- Implemented the LWSCS state machine in the simulator. (`OSW-2170 <https://rubinobs.atlassian.net//browse/OSW-2170>`_)


v0.5.0 (2026-03-09)
===================

New Features
------------

- Added basic support for the resetDrivesEl command. (`OSW-1927 <https://rubinobs.atlassian.net//browse/OSW-1927>`_)
- Added basic support for the calibrateEl command. (`OSW-1927 <https://rubinobs.atlassian.net//browse/OSW-1927>`_)


v0.4.0 (2026-02-25)
===================

Other Changes and Additions
---------------------------

- Removed backward compatibility with XML 24.3. (`OSW-1491 <https://rubinobs.atlassian.net//browse/OSW-1491>`_)


v0.3.10 (2026-01-29)
====================

Performance Enhancement
-----------------------

- Added option to disable rejection of small azimuth motions. (`OSW-1762 <https://rubinobs.atlassian.net//browse/OSW-1762>`_)


Other Changes and Additions
---------------------------

- Fixed the documentation build once more. (`OSW-1762 <https://rubinobs.atlassian.net//browse/OSW-1762>`_)


v0.3.9 (2026-01-15)
===================

Performance Enhancement
-----------------------

- Fixed a typo in an LLC name and its status command name. (`OSW-1681 <https://rubinobs.atlassian.net//browse/OSW-1681>`_)


Other Changes and Additions
---------------------------

- Fixed the documentation build. (`OSW-1681 <https://rubinobs.atlassian.net//browse/OSW-1681>`_)


v0.3.8 (2025-12-11)
===================

Performance Enhancement
-----------------------

- Avoided moveAz to same position again. (`OSW-1544 <https://rubinobs.atlassian.net//browse/OSW-1544>`_)


Other Changes and Additions
---------------------------

- Formatted imports with ruff. (`OSW-1544 <https://rubinobs.atlassian.net//browse/OSW-1544>`_)


v0.3.7 (2025-11-27)
===================

New Features
------------

- Added the BRAKES_ENGAGED_STATES list and Brake enum. (`OSW-1408 <https://rubinobs.atlassian.net//browse/OSW-1408>`_)
- Added support for the statusControl command. (`OSW-1408 <https://rubinobs.atlassian.net//browse/OSW-1408>`_)


v0.3.6 (2025-11-12)
===================

Performance Enhancement
-----------------------

- Improved handling of missing louvers enabled file. (`OSW-1388 <https://rubinobs.atlassian.net//browse/OSW-1388>`_)


v0.3.5 (2025-10-31)
===================

New Features
------------

- Extracted script to run the MTDome simulator. (`OSW-1294 <https://rubinobs.atlassian.net//browse/OSW-1294>`_)


Bug Fixes
---------

- Ensured that Not Connected errors are reported correctly. (`OSW-1294 <https://rubinobs.atlassian.net//browse/OSW-1294>`_)


v0.3.4 (2025-10-26)
===================

New Features
------------

- Added louvers details doc. (`OSW-1057 <https://rubinobs.atlassian.net//browse/OSW-1057>`_)
- Added AMCS and ThCS telemetry details doc. (`OSW-1057 <https://rubinobs.atlassian.net//browse/OSW-1057>`_)


Bug Fixes
---------

- Fix python package name. (`OSW-1057 <https://rubinobs.atlassian.net//browse/OSW-1057>`_)
- Fix ThCS schema file name. (`OSW-1057 <https://rubinobs.atlassian.net//browse/OSW-1057>`_)


Performance Enhancement
-----------------------

- Loading enabled louvers from a config file. (`OSW-1057 <https://rubinobs.atlassian.net//browse/OSW-1057>`_)


v0.3.3 (2025-10-23)
===================

Other Changes and Additions
---------------------------

- Formatted code with ruff. (`OSW-1058 <https://rubinobs.atlassian.net//browse/OSW-1058>`_)


v0.3.2 (2025-10-09)
===================

Performance Enhancement
-----------------------

- Updated ts-conda-build dependency version and conda build string. (`OSW-1207 <https://rubinobs.atlassian.net//browse/OSW-1207>`_)


v0.3.1 (2025-09-22)
===================

Bug Fixes
---------

- Fixed aperture shutter home command direction parameter. (`OSW-1066 <https://rubinobs.atlassian.net//browse/OSW-1066>`_)


v0.3.0 (2025-09-14)
===================

New Features
------------

- Added option to enable new temperature telemetry schema. (`OSW-331 <https://rubinobs.atlassian.net//browse/OSW-331>`_)
- Added resetDrivesLouvers command. (`OSW-1042 <https://rubinobs.atlassian.net//browse/OSW-1042>`_)
- Added log message indicating which louvers are enabled. (`OSW-1042 <https://rubinobs.atlassian.net//browse/OSW-1042>`_)
- Enabled all LCS commands. (`OSW-1042 <https://rubinobs.atlassian.net//browse/OSW-1042>`_)


Bug Fixes
---------

- Added missing 'direction' parameter to home command. (`OSW-1042 <https://rubinobs.atlassian.net//browse/OSW-1042>`_)
- Added reporting exception in status when not connected. (`OSW-1060 <https://rubinobs.atlassian.net//browse/OSW-1060>`_)


Performance Enhancement
-----------------------

- Removed all references to the old ApSCS states. (`OSW-1042 <https://rubinobs.atlassian.net//browse/OSW-1042>`_)
- Removed all references to the old thermal schema. (`OSW-1042 <https://rubinobs.atlassian.net//browse/OSW-1042>`_)


v0.2.15 (2025-08-08)
====================

Performance Enhancement
-----------------------

- Handle CancelledError better. (`OSW-806 <https://rubinobs.atlassian.net//browse/OSW-806>`_)


v0.2.14 (2025-08-01)
====================

Performance Enhancement
-----------------------

- Handle timeout errors with the fixed cRIO better. (`OSW-716 <https://rubinobs.atlassian.net//browse/OSW-716>`_)
- Stop running tasks with a condition instead of canceling them. (`OSW-716 <https://rubinobs.atlassian.net//browse/OSW-716>`_)
- Reduced the number of error and warning messages for commands that have not received a reply. (`OSW-716 <https://rubinobs.atlassian.net//browse/OSW-716>`_)


v0.2.13 (2025-06-11)
====================

New Features
------------

- Switch to towncrier. (`OSW-328 <https://rubinobs.atlassian.net//browse/OSW-328>`_)


Bug Fixes
---------

- Fix version module import. (`OSW-328 <https://rubinobs.atlassian.net//browse/OSW-328>`_)


Performance Enhancement
-----------------------

- Improve error reporting in case of a WiFi communication error. (`OSW-328 <https://rubinobs.atlassian.net//browse/OSW-328>`_)


=======
v0.2.12
=======

* Avoid unnecessary 'Not handling invalid target state' messages.
* Ensure that the ApSCS simulator correctly opens and closes.

=======
v0.2.11
=======

* Add GitHub actions.
* Improve handling of communication errors between the fixed and rotating parts.

=======
v0.2.10
=======

* Add temporary mapping for ApSCS states until XML 23.2 is released.
* Rename the searchZeroShutter command to home.
  For now it only supports homing the shutter.
  This needs to be revised if additional home commands are introduced in the future.

======
v0.2.9
======

* Remove ts_idl dependency from conda recipe and add ts_xml.

======
v0.2.8
======

* Add support for the capacitor banks dcBusVoltage telemetry item.

======
v0.2.7
======

* Enable the ApSCS setOperationalMode command.

======
v0.2.6
======

* Rewrite status commands task.

======
v0.2.5
======

* The status command does not wrap with the asyncio task by default.

======
v0.2.4
======

* Add the argument in ``MTDomeCom.one_periodic_task()`` to decide to wrap the callback or not to improve the performance.

======
v0.2.3
======
* Exit fault of APSCS under the normal operation.
* Add the lock to execute the non-status command first compared with the status related commands.
* Unify the tasks of state queries to a single one.

Requires:

* ts_tcpip
* ts_utils

======
v0.2.2
======
* Fix a tiny bug in the AMCS simulator.

Requires:

* ts_tcpip
* ts_utils

======
v0.2.1
======
* Make sure that the MotionState enum always is used as a string instead of an int.
* Make sure that the capacitor banks telemetry has the correct data types.
* Spelling and punctuation corrections.
* Split up exitFault to one command per subsystem.
* Add infrastructure to request subsystem statuses regularly.
* Fix race condition in telemetry code.

Requires:

* ts_tcpip
* ts_utils

======
v0.2.0
======
* Enable uploading documentation.
* Import all schemas.
* Extract all constants to a constants file.

Requires:

* ts_tcpip
* ts_utils

======
v0.1.0
======

* First release of the MTDome TCP/IP interface.
  All non-CSC code and documentation were moved from ts_mtdome to this project.

Requires:

* ts_tcpip
* ts_utils
