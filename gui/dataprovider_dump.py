'''
Created on 08.07.2015

@author: jrenken
'''

from qgis.PyQt.QtWidgets import QDialog
from qgis.PyQt.QtCore import pyqtSlot, Qt
from .ui_dataprovider_dump_base import Ui_DataproviderDumpBase


class DataProviderDump(QDialog, Ui_DataproviderDumpBase):
    '''
    classdocs
    '''

    def __init__(self, parent=None):
        '''
        Constructor
        '''
        super().__init__(parent)
        self.setupUi(self)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)

    def subscribeProvider(self, provider):
        self.labelProviderName.setText(provider.name)
        provider.newDataReceived.connect(self.appendParsed)
        provider.newRawDataReceived.connect(self.appendRawData)

    @pyqtSlot(str)
    def appendRawData(self, data):
        self.textBrowserRaw.append(data)

    @pyqtSlot(dict)
    def appendParsed(self, data):
        self.textBrowserParsed.append(str(data))
