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
import json
import logging
import socket
import struct
import uuid

# external packages
from PyQt5.QtCore import QTimer
import requests
import numpy as np

# local imports
from mw4.gui.utilities.toolsQtWidget import sleepAndEvents
from mw4.base.driverDataClass import DriverData
from mw4.base.tpool import Worker


class AlpacaClass(DriverData):
    """
    """

    log = logging.getLogger(__name__)

    ALPACA_TIMEOUT = 3
    CLIENT_ID = uuid.uuid4().int % 2**16
    DISCOVERY_PORT = 32227
    DISCOVERY_MESSAGE = b'alpacadiscovery1'
    DISCOVERY_TIMEOUT = 2

    # ASCOM Alpaca ImageBytes (application/imagebytes) transmission element
    # types mapped to the corresponding numpy dtypes.
    IMAGE_BYTES_DTYPES = {
        1: np.int16,
        2: np.int32,
        3: np.float64,
        4: np.float32,
        5: np.uint64,
        6: np.uint8,
        7: np.int64,
        8: np.uint16,
        9: np.uint32,
    }

    def __init__(self, app=None, data=None):
        super().__init__()

        self.app = app
        self.msg = app.msg
        self.data = data
        self.threadPool = app.threadPool
        self.updateRate = 1000
        self.loadConfig = False
        self.propertyExceptions = []

        self._host = ('localhost', 11111)
        self._port = 11111
        self._hostaddress = 'localhost'
        self.protocol = 'http'
        self.apiVersion = 1
        self._deviceName = ''
        self.deviceType = ''
        self.number = 0

        self.defaultConfig = {
            'deviceName': '',
            'deviceList': [],
            'hostaddress': 'localhost',
            'port': 11111,
            'apiVersion': 1,
            'user': '',
            'password': '',
            'updateRate': 1000,
        }

        self.deviceConnected = False
        self.serverConnected = False

        self.cycleDevice = QTimer()
        self.cycleDevice.setSingleShot(False)
        self.cycleDevice.timeout.connect(self.pollStatus)

        self.cycleData = QTimer()
        self.cycleData.setSingleShot(False)
        self.cycleData.timeout.connect(self.pollData)

    @property
    def host(self):
        return self._host

    @host.setter
    def host(self, value):
        self._host = value

    @property
    def hostaddress(self):
        return self._hostaddress

    @hostaddress.setter
    def hostaddress(self, value):
        self._hostaddress = value
        self._host = (self._hostaddress, self._port)

    @property
    def port(self):
        return self._port

    @port.setter
    def port(self, value):
        self._port = int(value)
        self._host = (self._hostaddress, self._port)

    @property
    def baseUrl(self):
        return self.generateBaseUrl()

    @property
    def deviceName(self):
        return self._deviceName

    @deviceName.setter
    def deviceName(self, value):
        self._deviceName = value
        valueSplit = value.split(':')
        if len(valueSplit) != 3:
            return
        self.deviceType = valueSplit[1].strip()
        self.number = valueSplit[2].strip()
        self.number = int(self.number)

    def generateBaseUrl(self):
        """
        :return: value for base url
        """
        val = '{0}://{1}:{2}/api/v{3}/{4}/{5}'.format(
            self.protocol,
            self.host[0],
            self.host[1],
            self.apiVersion,
            self.deviceType,
            self.number,
        )
        return val

    def discoverAPIVersion(self):
        """
        :return:
        """
        url = '{0}://{1}:{2}/management/apiversions'.format(
            self.protocol,
            self.host[0],
            self.host[1])

        uid = uuid.uuid4().int % 2**32
        data = {'ClientTransactionID': uid,
                'ClientID': self.CLIENT_ID}

        try:
            response = requests.get(url, params=data, timeout=self.ALPACA_TIMEOUT)
        except requests.exceptions.Timeout:
            t = 'Discover API version has timeout'
            self.log.debug(t)
            return None
        except requests.exceptions.ConnectionError:
            t = 'Discover API version has connection error'
            self.log.warning(t)
            return None
        except Exception as e:
            t = f'Discover API version has exception: [{e}]'
            self.log.error(t)
            return None

        if response.status_code == 400 or response.status_code == 500:
            t = f'Discover API version stat 400/500, [{response.text}]'
            self.log.warning(t)
            return None

        response = response.json()
        if response['ErrorNumber'] != 0:
            t = f'Discover API version response: [{response}]'
            self.log.warning(t)
            return None

        t = f'Discover API version response: [{response}]'
        self.log.trace(t)
        return response['Value']

    def discoverAlpacaDevices(self):
        """
        :return:
        """
        url = '{0}://{1}:{2}/management/v{3}/configureddevices'.format(
            self.protocol,
            self.host[0],
            self.host[1],
            self.apiVersion)

        uid = uuid.uuid4().int % 2**32
        data = {'ClientTransactionID': uid,
                'ClientID': self.CLIENT_ID}

        self.log.debug(f'Search devices GET [{url}] params [{data}]')
        try:
            response = requests.get(url, params=data, timeout=self.ALPACA_TIMEOUT)
        except requests.exceptions.Timeout:
            t = f'Search devices [{url}] has timeout'
            self.log.debug(t)
            return None
        except requests.exceptions.ConnectionError:
            t = f'Search devices [{url}] has connection error'
            self.log.warning(t)
            return None
        except Exception as e:
            t = f'Search devices has exception: [{e}]'
            self.log.error(t)
            return None

        self.log.debug(f'Search devices [{url}] status [{response.status_code}]')
        if response.status_code == 400 or response.status_code == 500:
            t = f'Search devices stat 400/500, [{response.text}]'
            self.log.warning(t)
            return None

        response = response.json()
        if response['ErrorNumber'] != 0:
            t = f'Search devices response: [{response}]'
            self.log.warning(t)
            return None

        self.log.debug(f'Search devices response: [{response}]')
        return response['Value']

    def getAlpacaProperty(self, valueProp, **data):
        """
        :param valueProp:
        :param data:
        :return:
        """
        if not self.deviceName:
            return None
        if valueProp in self.propertyExceptions:
            return None

        uid = uuid.uuid4().int % 2**32
        data['ClientTransactionID'] = uid
        data['ClientID'] = self.CLIENT_ID

        # for images we ask the server for the fast binary ImageBytes transfer
        # and fall back transparently to the legacy JSON path if not supported
        isImage = valueProp == 'imagearray'
        headers = {'Accept': 'application/imagebytes'} if isImage else None

        t = f'[{self.deviceName}] [{uid:10d}], get [{valueProp}], data:[{data}]'
        self.log.trace(t)

        try:
            response = requests.get(f'{self.baseUrl}/{valueProp}',
                                    params=data, headers=headers,
                                    timeout=self.ALPACA_TIMEOUT)
        except requests.exceptions.Timeout:
            t = f'[{self.deviceName}] [{uid:10d}] has timeout'
            self.log.debug(t)
            return None
        except requests.exceptions.ConnectionError:
            t = f'[{self.deviceName}] [{uid:10d}] has connection error'
            self.log.warning(t)
            return None
        except Exception as e:
            t = f'[{self.deviceName}] [{uid:10d}] has exception: [{e}]'
            self.log.error(t)
            return None

        if response.status_code == 400 or response.status_code == 500:
            t = f'[{self.deviceName}] [{uid:10d}], stat 400/500, [{response.text}]'
            self.log.warning(t)
            return None

        contentType = getattr(response, 'headers', {}).get('Content-Type', '')
        if isImage and 'application/imagebytes' in contentType:
            return self.decodeImageBytes(response.content, valueProp, uid)

        response = response.json()
        if response['ErrorNumber'] != 0:
            t = f'[{self.deviceName}] [{uid:10d}], response: [{response}]'
            self.log.warning(t)
            self.propertyExceptions.append(valueProp)
            return None

        if valueProp != 'imagearray':
            t = f'[{self.deviceName}] [{uid:10d}], response: [{response}]'
            self.log.trace(t)
        else:
            self.log.trace(f'[{self.deviceName}] [{uid:10d}]')

        return response['Value']

    def decodeImageBytes(self, content, valueProp, uid):
        """
        decodeImageBytes decodes an ASCOM Alpaca ImageBytes
        (application/imagebytes) payload. The 44 byte little-endian metadata
        header is followed by the raw image data starting at DataStart. The
        array is returned in [dim1, dim2] (NumX, NumY) order, matching the
        nested list shape the legacy JSON ImageArray path produced, so the
        downstream handling in retrieveFits stays unchanged.

        :param content: raw binary response body
        :param valueProp: requested property (for exception bookkeeping)
        :param uid: client transaction id (for logging)
        :return: numpy image array or None on failure
        """
        if len(content) < 44:
            t = f'[{self.deviceName}] [{uid:10d}], imagebytes too short'
            self.log.warning(t)
            return None

        errorNumber = struct.unpack_from('<i', content, 4)[0]
        dataStart = struct.unpack_from('<i', content, 16)[0]
        transmissionElementType = struct.unpack_from('<i', content, 24)[0]
        rank = struct.unpack_from('<i', content, 28)[0]
        dim1, dim2, dim3 = struct.unpack_from('<iii', content, 32)

        if errorNumber != 0:
            errorMessage = content[dataStart:].decode('utf-8', errors='replace')
            t = f'[{self.deviceName}] [{uid:10d}], imagebytes error ' \
                f'[{errorNumber}]: [{errorMessage}]'
            self.log.warning(t)
            self.propertyExceptions.append(valueProp)
            return None

        dtype = self.IMAGE_BYTES_DTYPES.get(transmissionElementType)
        if dtype is None:
            t = f'[{self.deviceName}] [{uid:10d}], imagebytes element type ' \
                f'[{transmissionElementType}]'
            self.log.warning(t)
            return None

        data = np.frombuffer(content, dtype=dtype, offset=dataStart)
        shape = (dim1, dim2, dim3) if rank == 3 else (dim1, dim2)
        self.log.trace(f'[{self.deviceName}] [{uid:10d}], imagebytes shape [{shape}]')
        return data.reshape(shape)

    def setAlpacaProperty(self, valueProp, **data):
        """
        :param valueProp:
        :param data:
        :return:
        """
        if not self.deviceName:
            return None
        if valueProp in self.propertyExceptions:
            return None

        uid = uuid.uuid4().int % 2**32
        t = f'[{self.deviceName}] [{uid:10d}], set [{valueProp}] to: [{data}]'
        self.log.trace(t)

        try:
            response = requests.put(f'{self.baseUrl}/{valueProp}',
                                    data=data, timeout=self.ALPACA_TIMEOUT)
        except requests.exceptions.Timeout:
            t = f'[{self.deviceName}] [{uid:10d}] has timeout'
            self.log.debug(t)
            return None
        except requests.exceptions.ConnectionError:
            t = f'[{self.deviceName}] [{uid:10d}] has connection error'
            self.log.warning(t)
            return None
        except Exception as e:
            t = f'[{self.deviceName}] [{uid:10d}] has exception: [{e}]'
            self.log.error(t)
            return None

        if response.status_code == 400 or response.status_code == 500:
            t = f'[{self.deviceName}] [{uid:10d}], stat 400/500, [{response.text}]'
            self.log.warning(t)
            return None

        response = response.json()
        if response['ErrorNumber'] != 0:
            t = f'[{self.deviceName}] [{uid:10d}], response: [{response}]'
            self.log.warning(t)
            self.propertyExceptions.append(valueProp)
            return None

        t = f'[{self.deviceName}] [{uid:10d}], response: [{response}]'
        self.log.trace(t)
        return response

    def getAndStoreAlpacaProperty(self, valueProp, element, elementInv=None):
        """
        :param valueProp:
        :param element:
        :param elementInv:
        :return: reset entry
        """
        value = self.getAlpacaProperty(valueProp)
        self.storePropertyToData(value, element, elementInv)
        return True

    def workerConnectDevice(self):
        """
        :return: success of reconnecting to server
        """
        self.propertyExceptions = []
        for retry in range(0, 10):
            self.setAlpacaProperty('connected', Connected=True)
            suc = self.getAlpacaProperty('connected')

            if suc:
                t = f'[{self.deviceName}] connected, [{retry}] retries'
                self.log.debug(t)
                break
            else:
                t = f' [{self.deviceName}] Connection retry: [{retry}]'
                self.log.info(t)
                sleepAndEvents(250)

        if not suc:
            self.msg.emit(2, 'ALPACA', 'Connect error', f'{self.deviceName}')
            self.deviceConnected = False
            self.serverConnected = False
            return False

        if not self.serverConnected:
            self.serverConnected = True
            self.signals.serverConnected.emit()

        if not self.deviceConnected:
            self.deviceConnected = True
            self.signals.deviceConnected.emit(f'{self.deviceName}')
            self.msg.emit(0, 'ALPACA', 'Device found', f'{self.deviceName}')

        return True

    def startTimer(self):
        """
        :return: true for test purpose
        """
        # updateRate comes from the json config as a float (e.g. 1000.0), but
        # QTimer.start expects an int msec - passing a float raises TypeError
        # and silently leaves the device without any status/data polling
        self.cycleData.start(int(self.updateRate))
        self.cycleDevice.start(int(self.updateRate))
        return True

    def stopTimer(self):
        """
        :return: true for test purpose
        """
        self.cycleData.stop()
        self.cycleDevice.stop()
        return True

    def workerGetInitialConfig(self):
        """
        :return:
        """
        self.data['DRIVER_INFO.DRIVER_NAME'] = self.getAlpacaProperty('name')
        self.data['DRIVER_INFO.DRIVER_VERSION'] = self.getAlpacaProperty('driverversion')
        self.data['DRIVER_INFO.DRIVER_EXEC'] = self.getAlpacaProperty('driverinfo')
        return True

    def workerPollStatus(self):
        """
        :return: success
        """
        suc = self.getAlpacaProperty('connected')
        if self.deviceConnected and not suc:
            self.deviceConnected = False
            self.signals.deviceDisconnected.emit(f'{self.deviceName}')
            self.msg.emit(0, 'ALPACA', 'Device remove', f'{self.deviceName}')

        elif not self.deviceConnected and suc:
            self.deviceConnected = True
            self.signals.deviceConnected.emit(f'{self.deviceName}')
            self.msg.emit(0, 'ALPACA', 'Device found', f'{self.deviceName}')

        return suc

    def processPolledData(self):
        pass

    def workerPollData(self):
        pass

    def pollData(self):
        """
        :return: success
        """
        if not self.deviceConnected:
            return False
        worker = Worker(self.workerPollData)
        worker.signals.result.connect(self.processPolledData)
        self.threadPool.start(worker)
        return True

    def pollStatus(self):
        """
        :return: success
        """
        if not self.deviceConnected:
            return False
        worker = Worker(self.workerPollStatus)
        self.threadPool.start(worker)
        return True

    def getInitialConfig(self):
        """
        :return: success
        """
        if not self.deviceConnected:
            return False
        worker = Worker(self.workerGetInitialConfig)
        self.threadPool.start(worker)
        return True

    def startCommunication(self):
        """
        :return: True for test purpose
        """
        self.data.clear()
        worker = Worker(self.workerConnectDevice)
        worker.signals.finished.connect(self.getInitialConfig)
        worker.signals.finished.connect(self.startTimer)
        self.threadPool.start(worker)
        return True

    def stopCommunication(self):
        """
        :return: true for test purpose
        """
        self.stopTimer()
        self.setAlpacaProperty('connected', Connected=False)
        self.deviceConnected = False
        self.serverConnected = False
        self.propertyExceptions = []
        self.signals.deviceDisconnected.emit(f'{self.deviceName}')
        self.signals.serverDisconnected.emit({f'{self.deviceName}': 0})
        self.msg.emit(0, 'ALPACA', 'Device  remove', f'{self.deviceName}')
        return True

    def discoverServers(self):
        """
        discoverServers runs the standard ASCOM Alpaca discovery protocol
        (IPv4). It broadcasts the ASCII probe 'alpacadiscovery1' as an UDP
        datagram to the well known discovery port 32227. Every Alpaca server on
        the local network answers with a JSON payload carrying the port its REST
        api listens on. As several Alpaca servers may run on the same host on
        different ports, all replies are collected until the socket times out.
        The server address is taken from the sender of each reply, so the api
        ports no longer have to be known/typed in by the user.

        :return: list of (hostaddress, port) tuples of all answering servers
        """
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        servers = []
        seen = set()
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.settimeout(self.DISCOVERY_TIMEOUT)
            self.log.debug(f'Discovery broadcast -> 255.255.255.255:'
                           f'[{self.DISCOVERY_PORT}] msg [{self.DISCOVERY_MESSAGE}] '
                           f'timeout [{self.DISCOVERY_TIMEOUT}]s')
            sock.sendto(self.DISCOVERY_MESSAGE,
                        ('255.255.255.255', self.DISCOVERY_PORT))
            while True:
                try:
                    data, sender = sock.recvfrom(1024)
                except socket.timeout:
                    break
                self.log.debug(f'Discovery reply from [{sender}] raw [{data}]')
                try:
                    response = json.loads(data.decode('ascii', errors='ignore'))
                    port = int(response['AlpacaPort'])
                except (ValueError, KeyError, TypeError) as e:
                    self.log.warning(f'Discovery bad reply from [{sender}] '
                                     f'[{data}]: [{e}]')
                    continue
                entry = (sender[0], port)
                if entry not in seen:
                    seen.add(entry)
                    servers.append(entry)
        except OSError as e:
            self.log.warning(f'Discovery socket error: [{e}]')
        finally:
            sock.close()

        self.log.debug(f'Discovery found servers: [{servers}]')
        return servers

    def discoverDevices(self, deviceType=''):
        """
        discoverDevices runs the standard Alpaca discovery, enumerates the
        configured devices on every answering server and returns the ones
        matching the requested device type / class. As discovered devices may
        live on different servers/ports, each returned entry carries its own
        host and port so the selection can be stored with the address it is
        reachable on.

        :param deviceType: alpaca device class to filter for
        :return: list of dicts {'name', 'host', 'port'} of matching devices
        """
        self.log.debug(f'Discovery start type [{deviceType}]')
        discoverList = []
        for host, port in self.discoverServers():
            self.hostaddress = host
            self.port = port
            devices = self.discoverAlpacaDevices()
            self.log.debug(f'Discovery [{host}:{port}] devices: [{devices}]')
            if not devices:
                continue
            for x in devices:
                match = x.get('DeviceType', '').lower() == deviceType
                self.log.debug(f'Discovery [{host}:{port}] candidate [{x}] '
                               f'matches type [{deviceType}]: [{match}]')
                if not match:
                    continue
                name = f'{x["DeviceName"]}:{deviceType}:{x["DeviceNumber"]}'
                discoverList.append({'name': name, 'host': host, 'port': port})

        self.log.debug(f'Discovery type [{deviceType}] result: [{discoverList}]')
        return discoverList
