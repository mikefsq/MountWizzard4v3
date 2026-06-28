############################################################
# -*- coding: utf-8 -*-
#
#       #   #  #   #   #    #
#      ##  ##  #  ##  #    #
#     # # # #  # # # #    #  #
#    #  ##  #  ##  ##    ######
#   #   #   #  #   #       #
#
# Python-based Tool for interaction with the 10micron mounts
# GUI with PyQT5 for python
#
# written in python3, (c) 2019-2023 by mworion
# Licence APL2.0
#
###########################################################
# standard libraries
import pytest
import unittest.mock as mock

# external packages

# local import
from tests.unit_tests.unitTestAddOns.baseTestApp import App
from mw4.logic.focuser.focuserAlpaca import FocuserAlpaca
from mw4.base.driverDataClass import Signals


@pytest.fixture(autouse=True, scope='function')
def function():
    func = FocuserAlpaca(app=App(), signals=Signals(), data={})
    yield func


def test_workerGetInitialConfig_1(function):
    with mock.patch.object(function,
                           'getAlpacaProperty',
                           return_value=12345):
        suc = function.workerGetInitialConfig()
        assert suc
        assert function.data['ABS_FOCUS_POSITION.FOCUS_ABSOLUTE_POSITION'] == 12345


def test_workerPollData_1(function):
    function.deviceConnected = False
    with mock.patch.object(function,
                           'getAlpacaProperty',
                           return_value=1):
        suc = function.workerPollData()
        assert not suc


def test_workerPollData_2(function):
    function.deviceConnected = True
    with mock.patch.object(function,
                           'getAlpacaProperty',
                           return_value=1):
        suc = function.workerPollData()
        assert suc
        assert function.data['ABS_FOCUS_POSITION.FOCUS_ABSOLUTE_POSITION'] == 1


def test_move_1(function):
    function.deviceConnected = False
    with mock.patch.object(function,
                           'setAlpacaProperty'):
        suc = function.move(position=0)
        assert not suc


def test_move_2(function):
    function.deviceConnected = True
    with mock.patch.object(function,
                           'setAlpacaProperty') as setProp:
        suc = function.move(position=18991.0)
        assert suc
        # alpaca focuser Move needs an Int32, not a float like 18991.0
        setProp.assert_called_with('move', Position=18991)
        assert isinstance(setProp.call_args.kwargs['Position'], int)


def test_halt_1(function):
    function.deviceConnected = False
    with mock.patch.object(function,
                           'setAlpacaProperty'):
        suc = function.halt()
        assert not suc


def test_halt_2(function):
    function.deviceConnected = True
    with mock.patch.object(function,
                           'setAlpacaProperty'):
        suc = function.halt()
        assert suc
