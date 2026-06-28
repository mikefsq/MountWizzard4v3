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
import socket
import struct
from unittest import mock

# external packages
import PyQt5
import pytest
from PyQt5.QtCore import QThreadPool, QTimer
import requests
import numpy as np

# local import
import mw4.base.alpacaClass
from mw4.base.alpacaClass import AlpacaClass
from mw4.base.loggerMW import setupLogging
from mw4.base.driverDataClass import Signals
from tests.unit_tests.unitTestAddOns.baseTestApp import App

setupLogging()


@pytest.fixture(autouse=True, scope='function')
def function():

    with mock.patch.object(QTimer,
                           'start'):
        func = AlpacaClass(app=App(), data={})
        func.signals = Signals()
        yield func


def test_properties_1(function):
    function.host = ('localhost', 11111)
    function.hostaddress = 'localhost'
    function.port = 11111
    function.deviceName = 'test'
    function.deviceName = 'test:2'
    function.apiVersion = 1
    function.protocol = 1


def test_properties_2(function):
    host = function.host
    assert host == ('localhost', 11111)
    assert function.hostaddress == 'localhost'
    assert function.port == 11111
    assert function.deviceName == ''
    assert function.apiVersion == 1
    assert function.protocol == 'http'


def test_properties_3(function):
    function.deviceName = 'test:camera:3'
    assert function.deviceName == 'test:camera:3'
    assert function.deviceType == 'camera'
    assert function.number == 3


def test_baseUrl_1(function):
    function.deviceName = 'test:camera:3'
    val = function.generateBaseUrl()
    assert val == 'http://localhost:11111/api/v1/camera/3'


def test_discoverAPIVersion_1(function):
    with mock.patch.object(requests,
                           'get',
                           side_effect=Exception()):
        val = function.discoverAPIVersion()
        assert val is None


def test_discoverAPIVersion_2(function):
    with mock.patch.object(requests,
                           'get',
                           side_effect=requests.exceptions.Timeout):
        val = function.discoverAPIVersion()
        assert val is None


def test_discoverAPIVersion_3(function):
    with mock.patch.object(requests,
                           'get',
                           side_effect=requests.exceptions.ConnectionError):
        val = function.discoverAPIVersion()
        assert val is None


def test_discoverAPIVersion_4(function):
    class Test:
        status_code = 400
        text = 'test'

    function.deviceName = 'test'

    with mock.patch.object(requests,
                           'get',
                           return_value=Test()):
        val = function.discoverAPIVersion()
        assert val is None


def test_discoverAPIVersion_5(function):
    class Test:
        status_code = 200
        text = 'test'

        @staticmethod
        def json():
            return {'ErrorNumber': 1,
                    'ErrorMessage': 'msg',
                    'Value': 'test'}

    with mock.patch.object(requests,
                           'get',
                           return_value=Test()):
        val = function.discoverAPIVersion()
        assert val is None


def test_discoverAPIVersion_6(function):
    class Test:
        status_code = 200
        text = 'test'

        @staticmethod
        def json():
            return {'ErrorNumber': 0,
                    'ErrorMessage': 'msg',
                    'Value': 'test'}

    with mock.patch.object(requests,
                           'get',
                           return_value=Test()):
        val = function.discoverAPIVersion()
        assert val == 'test'


def test_discoverAlpacaDevices_1(function):
    with mock.patch.object(requests,
                           'get',
                           side_effect=Exception):
        val = function.discoverAlpacaDevices()
        assert val is None


def test_discoverAlpacaDevices_2(function):
    with mock.patch.object(requests,
                           'get',
                           side_effect=requests.exceptions.Timeout):
        val = function.discoverAlpacaDevices()
        assert val is None


def test_discoverAlpacaDevices_3(function):
    with mock.patch.object(requests,
                           'get',
                           side_effect=requests.exceptions.ConnectionError):
        val = function.discoverAlpacaDevices()
        assert val is None


def test_discoverAlpacaDevices_4(function):
    class Test:
        status_code = 400
        text = 'test'

    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'get',
                           return_value=Test()):
        val = function.discoverAlpacaDevices()
        assert val is None


def test_discoverAlpacaDevices_5(function):
    class Test:
        status_code = 200
        text = 'test'

        @staticmethod
        def json():
            return {'ErrorNumber': 1,
                    'ErrorMessage': 'msg',
                    'Value': 'test'}

    with mock.patch.object(requests,
                           'get',
                           return_value=Test()):
        val = function.discoverAlpacaDevices()
        assert val is None


def test_discoverAlpacaDevices_6(function):
    class Test:
        status_code = 200
        text = 'test'

        @staticmethod
        def json():
            return {'ErrorNumber': 0,
                    'ErrorMessage': 'msg',
                    'Value': 'test'}

    with mock.patch.object(requests,
                           'get',
                           return_value=Test()):
        val = function.discoverAlpacaDevices()
        assert val == 'test'


def test_getAlpacaProperty_1(function):
    val = function.getAlpacaProperty('')
    assert val is None


def test_getAlpacaProperty_3(function):
    function.deviceName = 'test'
    function.propertyExceptions = ['test']
    val = function.getAlpacaProperty('test')
    assert val is None


def test_getAlpacaProperty_4(function):
    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'get',
                           side_effect=requests.exceptions.Timeout):
        val = function.getAlpacaProperty('test')
        assert val is None


def test_getAlpacaProperty_5(function):
    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'get',
                           side_effect=requests.exceptions.ConnectionError):
        val = function.getAlpacaProperty('test')
        assert val is None


def test_getAlpacaProperty_6(function):
    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'get',
                           side_effect=Exception):
        val = function.getAlpacaProperty('test')
        assert val is None


def test_getAlpacaProperty_7(function):
    class Test:
        status_code = 400
        text = 'test'
    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'get',
                           return_value=Test()):
        val = function.getAlpacaProperty('test')
        assert val is None


def test_getAlpacaProperty_8(function):
    class Test:
        status_code = 200
        text = 'test'

        @staticmethod
        def json():
            return {'ErrorNumber': 1,
                    'ErrorMessage': 'msg'}

    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'get',
                           return_value=Test()):
        val = function.getAlpacaProperty('test')
        assert val is None
        assert 'test' in function.propertyExceptions


def test_getAlpacaProperty_9(function):
    class Test:
        status_code = 200
        text = 'test'

        @staticmethod
        def json():
            return {'ErrorNumber': 0,
                    'ErrorMessage': 'msg',
                    'Value': 'test'}

    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'get',
                           return_value=Test()):
        val = function.getAlpacaProperty('test')
        assert val == 'test'


def test_getAlpacaProperty_10(function):
    class Test:
        status_code = 200
        text = 'test'

        @staticmethod
        def json():
            return {'ErrorNumber': 0,
                    'ErrorMessage': 'msg',
                    'Value': 'imagearray'}

    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'get',
                           return_value=Test()):
        val = function.getAlpacaProperty('imagearray')
        assert val == 'imagearray'


def buildImageBytes(pixels, elementType=8, rank=2, dim1=2, dim2=2, dim3=0,
                    errorNumber=0, dataStart=44):
    """build a minimal ASCOM Alpaca imagebytes payload for tests"""
    header = struct.pack('<iiiiiiiiiii',
                         1,            # MetadataVersion
                         errorNumber,  # ErrorNumber
                         0,            # ClientTransactionID
                         0,            # ServerTransactionID
                         dataStart,    # DataStart
                         elementType,  # ImageElementType
                         elementType,  # TransmissionElementType
                         rank,         # Rank
                         dim1, dim2, dim3)
    return header + pixels


def test_getAlpacaProperty_imagebytes_1(function):
    arr = np.array([[1, 2], [3, 4]], dtype=np.uint16)
    content = buildImageBytes(arr.tobytes())

    class Test:
        status_code = 200
        text = 'test'
        headers = {'Content-Type': 'application/imagebytes'}
    Test.content = content

    function.deviceName = 'test'
    with mock.patch.object(requests, 'get', return_value=Test()):
        val = function.getAlpacaProperty('imagearray')
        assert isinstance(val, np.ndarray)
        assert val.shape == (2, 2)
        assert val.dtype == np.uint16
        assert (val == arr).all()


def test_decodeImageBytes_1(function):
    arr = np.arange(6, dtype=np.int32).reshape(2, 3)
    content = buildImageBytes(arr.tobytes(), elementType=2, dim1=2, dim2=3)
    function.deviceName = 'test'
    val = function.decodeImageBytes(content, 'imagearray', 1)
    assert val.shape == (2, 3)
    assert val.dtype == np.int32
    assert (val == arr).all()


def test_decodeImageBytes_2_too_short(function):
    function.deviceName = 'test'
    val = function.decodeImageBytes(b'short', 'imagearray', 1)
    assert val is None


def test_decodeImageBytes_3_errorNumber(function):
    msg = b'device error'
    content = buildImageBytes(msg, errorNumber=1)
    function.deviceName = 'test'
    val = function.decodeImageBytes(content, 'imagearray', 1)
    assert val is None
    assert 'imagearray' in function.propertyExceptions


def test_decodeImageBytes_4_unknown_type(function):
    content = buildImageBytes(b'\x00\x00\x00\x00', elementType=99)
    function.deviceName = 'test'
    val = function.decodeImageBytes(content, 'imagearray', 1)
    assert val is None


def test_decodeImageBytes_5_rank3(function):
    arr = np.arange(8, dtype=np.uint16).reshape(2, 2, 2)
    content = buildImageBytes(arr.tobytes(), rank=3, dim1=2, dim2=2, dim3=2)
    function.deviceName = 'test'
    val = function.decodeImageBytes(content, 'imagearray', 1)
    assert val.shape == (2, 2, 2)
    assert (val == arr).all()


def test_setAlpacaProperty_1(function):
    val = function.setAlpacaProperty('')
    assert val is None


def test_setAlpacaProperty_3(function):
    function.deviceName = 'test'
    function.propertyExceptions = ['test']
    val = function.setAlpacaProperty('test')
    assert val is None


def test_setAlpacaProperty_4(function):
    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'put',
                           side_effect=requests.exceptions.Timeout):
        val = function.setAlpacaProperty('test')
        assert val is None


def test_setAlpacaProperty_5(function):
    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'put',
                           side_effect=requests.exceptions.ConnectionError):
        val = function.setAlpacaProperty('test')
        assert val is None


def test_setAlpacaProperty_6(function):
    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'put',
                           side_effect=Exception):
        val = function.setAlpacaProperty('test')
        assert val is None


def test_setAlpacaProperty_7(function):
    class Test:
        status_code = 400
        text = 'test'
    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'put',
                           return_value=Test()):
        val = function.setAlpacaProperty('test')
        assert val is None


def test_setAlpacaProperty_8(function):
    class Test:
        status_code = 200
        text = 'test'

        @staticmethod
        def json():
            return {'ErrorNumber': 1,
                    'ErrorMessage': 'msg'}

    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'put',
                           return_value=Test()):
        val = function.setAlpacaProperty('test')
        assert val is None
        assert 'test' in function.propertyExceptions


def test_setAlpacaProperty_9(function):
    class Test:
        status_code = 200
        text = 'test'

        @staticmethod
        def json():
            return {'ErrorNumber': 0,
                    'ErrorMessage': 'msg',
                    'Value': 'test'}

    function.deviceName = 'test'
    with mock.patch.object(requests,
                           'put',
                           return_value=Test()):
        val = function.setAlpacaProperty('test')
        assert val == {'ErrorNumber': 0,
                       'ErrorMessage': 'msg',
                       'Value': 'test'}


def test_getAndStoreAlpacaProperty(function):
    with mock.patch.object(function,
                           'getAlpacaProperty'):
        with mock.patch.object(function,
                               'storePropertyToData'):
            suc = function.getAndStoreAlpacaProperty(10, 'YES', 'NO')
            assert suc


def test_workerConnectDevice_1(function):
    function.serverConnected = False
    function.deviceConnected = False
    with mock.patch.object(mw4.base.alpacaClass,
                           'sleepAndEvents'):
        with mock.patch.object(function,
                               'setAlpacaProperty'):
            with mock.patch.object(function,
                                   'getAlpacaProperty',
                                   return_value=False):
                suc = function.workerConnectDevice()
                assert not suc
                assert not function.serverConnected
                assert not function.deviceConnected


def test_workerConnectDevice_2(function):
    function.serverConnected = False
    function.deviceConnected = False
    with mock.patch.object(mw4.base.alpacaClass,
                           'sleepAndEvents'):
        with mock.patch.object(function,
                               'setAlpacaProperty'):
            with mock.patch.object(function,
                                   'getAlpacaProperty',
                                   return_value=True):
                suc = function.workerConnectDevice()
                assert suc
                assert function.serverConnected
                assert function.deviceConnected


def test_startTimer(function):
    suc = function.startTimer()
    assert suc


def test_startTimer_floatUpdateRate(function):
    # config stores updateRate as a float; QTimer.start needs an int msec
    function.updateRate = 1000.0
    with mock.patch.object(function.cycleData, 'start') as md, \
         mock.patch.object(function.cycleDevice, 'start') as ds:
        suc = function.startTimer()
        assert suc
        md.assert_called_once_with(1000)
        ds.assert_called_once_with(1000)
        assert type(md.call_args.args[0]) is int


def test_stopTimer(function):
    with mock.patch.object(PyQt5.QtCore.QTimer,
                           'stop'):
        suc = function.stopTimer()
        assert suc


def test_workerGetInitialConfig_1(function):
    with mock.patch.object(function,
                           'getAlpacaProperty',
                           return_value='test'):
        suc = function.workerGetInitialConfig()
        assert suc
        assert function.data['DRIVER_INFO.DRIVER_NAME'] == 'test'
        assert function.data['DRIVER_INFO.DRIVER_VERSION'] == 'test'
        assert function.data['DRIVER_INFO.DRIVER_EXEC'] == 'test'


def test_workerPollStatus_1(function):
    function.deviceConnected = True
    with mock.patch.object(function,
                           'getAlpacaProperty',
                           return_value=False):
        suc = function.workerPollStatus()
        assert not suc
        assert not function.deviceConnected


def test_workerPollStatus_2(function):
    function.deviceConnected = False
    with mock.patch.object(function,
                           'getAlpacaProperty',
                           return_value=True):
        suc = function.workerPollStatus()
        assert suc
        assert function.deviceConnected


def test_processPolledData(function):
    function.processPolledData()


def test_workerPollData(function):
    function.workerPollData()


def test_pollData_1(function):
    function.deviceConnected = True
    with mock.patch.object(function.threadPool,
                           'start'):
        suc = function.pollData()
        assert suc


def test_pollData_2(function):
    function.deviceConnected = False
    with mock.patch.object(function.threadPool,
                           'start'):
        suc = function.pollData()
        assert not suc


def test_pollStatus_1(function):
    function.deviceConnected = True
    with mock.patch.object(function.threadPool,
                           'start'):
        suc = function.pollStatus()
        assert suc


def test_pollStatus_2(function):
    function.deviceConnected = False
    with mock.patch.object(function.threadPool,
                           'start'):
        suc = function.pollStatus()
        assert not suc


def test_getInitialConfig_1(function):
    function.deviceConnected = True
    with mock.patch.object(function.threadPool,
                           'start'):
        suc = function.getInitialConfig()
        assert suc


def test_getInitialConfig_2(function):
    function.deviceConnected = False
    with mock.patch.object(function.threadPool,
                           'start'):
        suc = function.getInitialConfig()
        assert not suc


def test_startCommunication(function):
    with mock.patch.object(function.threadPool,
                           'start'):
        suc = function.startCommunication()
        assert suc


def test_stopCommunication_1(function):
    function.deviceConnected = True
    function.serverConnected = True
    function.deviceName = 'test'
    with mock.patch.object(function,
                           'stopTimer'):
        with mock.patch.object(function,
                               'setAlpacaProperty'):
            suc = function.stopCommunication()
            assert suc
            assert not function.serverConnected
            assert not function.deviceConnected


def test_discoverServers_1(function):
    sock = mock.MagicMock()
    sock.recvfrom.side_effect = [
        (b'{"AlpacaPort": 11111}', ('192.168.1.10', 32227)),
        (b'{"AlpacaPort": 11112}', ('192.168.1.11', 32227)),
        socket.timeout,
    ]
    with mock.patch.object(socket, 'socket', return_value=sock):
        val = function.discoverServers()
        assert val == [('192.168.1.10', 11111), ('192.168.1.11', 11112)]


def test_discoverServers_2(function):
    sock = mock.MagicMock()
    sock.recvfrom.side_effect = socket.timeout
    with mock.patch.object(socket, 'socket', return_value=sock):
        val = function.discoverServers()
        assert val == []


def test_discoverServers_3(function):
    sock = mock.MagicMock()
    sock.sendto.side_effect = OSError
    with mock.patch.object(socket, 'socket', return_value=sock):
        val = function.discoverServers()
        assert val == []


def test_discoverServers_4(function):
    sock = mock.MagicMock()
    sock.recvfrom.side_effect = [
        (b'not json', ('192.168.1.10', 32227)),
        socket.timeout,
    ]
    with mock.patch.object(socket, 'socket', return_value=sock):
        val = function.discoverServers()
        assert val == []


def test_discoverServers_5(function):
    sock = mock.MagicMock()
    sock.recvfrom.side_effect = [
        (b'{"AlpacaPort": 11111}', ('192.168.1.10', 32227)),
        (b'{"AlpacaPort": 11111}', ('192.168.1.10', 32227)),
        socket.timeout,
    ]
    with mock.patch.object(socket, 'socket', return_value=sock):
        val = function.discoverServers()
        assert val == [('192.168.1.10', 11111)]


def test_discoverDevices_1(function):
    with mock.patch.object(function,
                           'discoverServers',
                           return_value=[('192.168.1.10', 11111)]), \
         mock.patch.object(function,
                           'discoverAlpacaDevices',
                           return_value=[{'DeviceName': 'test',
                                          'DeviceNumber': 1,
                                          'DeviceType': 'Dome',
                                          },
                                         {'DeviceName': 'test1',
                                          'DeviceNumber': 3,
                                          'DeviceType': 'Dome',
                                          },
                                         ]):
        val = function.discoverDevices('dome')
        assert val == [
            {'name': 'test:dome:1', 'host': '192.168.1.10', 'port': 11111},
            {'name': 'test1:dome:3', 'host': '192.168.1.10', 'port': 11111},
        ]


def test_discoverDevices_2(function):
    with mock.patch.object(function,
                           'discoverServers',
                           return_value=[]):
        val = function.discoverDevices('dome')
        assert val == []


def test_discoverDevices_3(function):
    with mock.patch.object(function,
                           'discoverServers',
                           return_value=[('192.168.1.10', 11111),
                                         ('192.168.1.11', 11112)]), \
         mock.patch.object(function,
                           'discoverAlpacaDevices',
                           side_effect=[[{'DeviceName': 'camA',
                                          'DeviceNumber': 0,
                                          'DeviceType': 'Camera'}],
                                        [{'DeviceName': 'efw',
                                          'DeviceNumber': 0,
                                          'DeviceType': 'Camera'}]]):
        val = function.discoverDevices('camera')
        assert val == [
            {'name': 'camA:camera:0', 'host': '192.168.1.10', 'port': 11111},
            {'name': 'efw:camera:0', 'host': '192.168.1.11', 'port': 11112},
        ]
