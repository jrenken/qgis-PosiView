# -*- coding: utf-8 -*-
'''
Created on 05.06.2015

@author: jrenken
'''

import os
from ast import literal_eval
from qgis.PyQt.QtCore import QSettings, QCoreApplication
from qgis.PyQt.QtGui import QColorConstants
from qgis.core import Qgis
from .mobile_item import MobileItem
from .dataprovider.data_provider import DataProvider


class PosiViewProject():
    '''PosiView project holds all the provider and mobile items
       and manages the configuration
    '''

    def __init__(self, iface):
        '''
        Constructor
        :param iface: An interface instance that will be passed to this class
            which provides the hook by which you can manipulate the QGIS
            application at run time.
        :type iface: QgsInterface
        :param params: A dictionary defining the properties of the project
        :type params: dictionary
        '''

        self.iface = iface
        self.dataProviders = {}
        self.mobileItems = {}
        self.missionInfo = {'cruise': 'CruiseXX', 'dive': 'DiveX', 'station': '#xxx'}
        self.recorderPath = os.path.expanduser('~')
        self.autoRecord = False
        self.prefixMission = False
        self.notifyDuration = 0
        self.showUtcClock = False
        self.narrowScreen = False
        self.n = False
        self.enableLasso = False
        self.lassoRadii = []
        self.lassoColor = "red"
        self.defaultFormat = 5
        self.trackingStarted = False
        self.trackCache = {}

    def startTracking(self):
        if not self.trackingStarted:
            for _, v in self.dataProviders.items():
                v.start()
            self.trackingStarted = True

    def stopTracking(self):
        if self.trackingStarted:
            for _, v in self.dataProviders.items():
                v.stop()
            self.trackingStarted = False

    def loadSettings(self, iniFile=None):
        self.read(iniFile)
        for k in self.mobileItems:
            item = self.mobileItems[k]
            for key in item.dataProvider:
                item.subscribePositionProvider(self.dataProviders[key], item.dataProvider[key])

    def properties(self):
        props = {}
        props['Mission'] = self.missionInfo
        props['RecorderPath'] = self.recorderPath
        props['AutoRecord'] = self.autoRecord
        props['PrefixMission'] = self.prefixMission
        props['NotifyDuration'] = self.notifyDuration
        props['ShowUtcClock'] = self.showUtcClock
        props['NarrowScreen'] = self.narrowScreen
        props['CleanStatusBar'] = self.cleanStatusBar
        props['EnableLasso'] = self.enableLasso
        props['LassoRadii'] = self.lassoRadii
        props['LassoColor'] = self.lassoColor
        props['DefaultFormat'] = self.defaultFormat
        m = {}
        for k in self.mobileItems:
            p = self.mobileItems[k].properties()
            m[p['Name']] = p
        props['Mobiles'] = m
        pr = {}
        for k in self.dataProviders:
            p = self.dataProviders[k].properties()
            pr[p['Name']] = p
        props['Provider'] = pr
        return props

    def setProperties(self, properties):
        tracking = self.trackingStarted
        self.unload()
        self.load(properties)
        if tracking:
            self.startTracking()

    def load(self, properties):
        self.missionInfo = properties.get('Mission', {'cruise': 'CruiseXX', 'dive': 'DiveX', 'station': '#xxx'})
        self.recorderPath = properties.get('RecorderPath', os.path.expanduser('~'))
        self.autoRecord = bool(properties.get('AutoRecord', False))
        self.prefixMission = bool(properties.get('PrefixMission', False))
        self.notifyDuration = int(properties.get('NotifyDuration', 0))
        self.showUtcClock = properties.get('ShowUtcClock', False)
        self.narrowScreen = properties.get('NarrowScreen', False)
        self.cleanStatusBar = properties.get('CleanStatusBar', False)
        self.enableLasso = properties.get('EnableLasso', False)
        self.lassoRadii = properties.get('LassoRadii', [])
        self.lassoColor = properties.get('LassoColor', QColorConstants.Red)
        self.defaultFormat = properties.get('DefaultFormat', False)

        pr = properties['Provider']
        for k in pr:
            p = DataProvider(pr[k])
            self.dataProviders[p.name] = p

        mob = properties['Mobiles']
        for k in mob:
            mob[k]['NotifyDuration'] = self.notifyDuration
            m = MobileItem(self.iface, mob[k])
            self.mobileItems[m.name] = m
            try:
                m.applyTrack(self.trackCache[m.name])
            except KeyError:
                pass

            for k1 in m.dataProvider:
                try:
                    m.subscribePositionProvider(self.dataProviders[k1], m.dataProvider[k1])
                except KeyError:
                    self.iface.messageBar().pushMessage(self.tr(u'Error'),
                                                        self.tr(u"Can't subscribe dataprovider: ") + k1 + self.tr(u' for ') + m.name,
                                                        level=Qgis.MessageLevel.Critical, duration=5)
        self.trackCache.clear()

    def unload(self):
        self.stopTracking()
        self.dataProviders.clear()
        for _, m in self.mobileItems.items():
            self.trackCache[m.name] = m.getTrack()
            m.removeFromCanvas()
        self.mobileItems.clear()

    def convertToBestType(self, val):
        try:
            return int(val)
        except ValueError:
            try:
                return float(val)
            except ValueError:
                try:
                    return literal_eval(val)
                except Exception:
                    return val

    def read(self, iniFile=None):
        if iniFile is not None:
            s = QSettings(iniFile, QSettings.Format.IniFormat)
        else:
            s = QSettings()
        properties = {}
        properties['Mobiles'] = {}
        s.beginGroup('PosiView')
        count = s.beginReadArray('Mobiles')
        for i in range(count):
            s.setArrayIndex(i)
            mobile = {}
            for k in s.childKeys():
                mobile[k] = self.convertToBestType(s.value(k))
            mobile['Name'] = s.value('Name', 'Mobile_{:d}'.format(i), type=str)
            properties['Mobiles'][mobile['Name']] = mobile
        s.endArray()

        properties['Provider'] = {}
        count = s.beginReadArray('DataProvider')
        for i in range(count):
            s.setArrayIndex(i)
            provider = {}
            for k in s.childKeys():
                provider[k] = self.convertToBestType(s.value(k))
            provider['Name'] = s.value('Name', 'Provider_{:d}'.format(i), type=str)
            properties['Provider'][provider['Name']] = provider
        s.endArray()
        properties['Mission'] = {}
        properties['Mission']['cruise'] = s.value('Mission/Cruise', 'CruiseXX')
        properties['Mission']['dive'] = s.value('Mission/Dive', 'DiveX')
        properties['Mission']['station'] = s.value('Mission/Station', '#xxx')
        properties['RecorderPath'] = s.value('Recorder/Path', os.path.expanduser('~'))
        properties['AutoRecord'] = s.value('Recorder/AutoRecord', False, type=bool)
        properties['PrefixMission'] = s.value('Recorder/PrefixMission', False, type=bool)
        properties['NotifyDuration'] = s.value('Misc/NotifyDuration', 0, type=int)
        properties['ShowUtcClock'] = s.value('Misc/ShowUtcClock', False, type=bool)
        properties['NarrowScreen'] = s.value('Misc/NarrowScreen', False, type=bool)
        properties['CleanStatusBar'] = s.value('Misc/CleanStatusBar', False, type=bool)
        properties['EnableLasso'] = s.value('Misc/Lasso/Enable', False, type=bool)
        properties['LassoRadii'] = s.value('Misc/Lasso/Radii', [], type=list)
        properties['LassoColor'] = s.value('Misc/Lasso/Color', "red")
        properties['DefaultFormat'] = s.value('Misc/DefaultFormat', 5, type=int)
        s.endGroup()
        return properties

    def store(self, iniFile=None, properties=None):
        if iniFile is not None:
            s = QSettings(iniFile, QSettings.Format.IniFormat)
        else:
            s = QSettings()

        if properties is None:
            properties = self.properties()

        s.beginGroup('PosiView')
        s.remove('Mobiles')
        s.remove('DataProvider')
        idx = 0
        s.beginWriteArray('Mobiles')
        try:
            for _, v in properties['Mobiles'].items():
                s.setArrayIndex(idx)
                for k1, v1 in v.items():
                    s.setValue(k1, str(v1))
                idx += 1
        except KeyError:
            pass
        s.endArray()
        idx = 0
        s.beginWriteArray('DataProvider')
        try:
            for _, v in properties['Provider'].items():
                s.setArrayIndex(idx)
                for k1, v1 in v.items():
                    s.setValue(k1, str(v1))
                idx += 1
        except KeyError:
            pass
        s.endArray()
        s.setValue('Mission/Cruise', properties['Mission']['cruise'])
        s.setValue('Mission/Dive', properties['Mission']['dive'])
        s.setValue('Mission/Station', properties['Mission']['station'])
        s.setValue('Recorder/Path', properties['RecorderPath'])
        s.setValue('Recorder/AutoRecord', properties['AutoRecord'])
        s.setValue('Recorder/PrefixMission', properties['PrefixMission'])
        s.setValue('Misc/NotifyDuration', properties['NotifyDuration'])
        s.setValue('Misc/ShowUtcClock', properties['ShowUtcClock'])
        s.setValue('Misc/NarrowScreen', properties['NarrowScreen'])
        s.setValue('Misc/CleanStatusBar', properties['CleanStatusBar'])
        s.setValue('Misc/Lasso/Enable', properties['EnableLasso'])
        s.setValue('Misc/Lasso/Radii', properties['LassoRadii'])
        s.setValue('Misc/Lasso/Color', properties['LassoColor'])
        s.setValue('Misc/DefaultFormat', properties['DefaultFormat'])
        s.endGroup()

    # noinspection PyMethodMayBeStatic
    def tr(self, message):
        """Get the translation for a string using Qt translation API.

        We implement this ourselves since we do not inherit QObject.

        :param message: String for translation.
        :type message: str, QString

        :returns: Translated version of message.
        :rtype: QString
        """
        # noinspection PyTypeChecker,PyArgumentList,PyCallByClass
        return QCoreApplication.translate('PosiViewProject', message)
