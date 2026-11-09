'''
Created on 08.07.2015

@author: jrenken
'''

import os
from qgis.PyQt import uic
from qgis.PyQt.QtWidgets import QDialog
from qgis.PyQt.QtCore import pyqtSlot, Qt
from PosiView.gui.ui_dataprovider_dump_base import Ui_DataproviderDumpBase

# FORM_CLASS, BASE_CLASS = uic.loadUiType(os.path.join(
#     os.path.split(os.path.dirname(__file__))[0], 'ui', 'dataprovider_dump_base.ui'))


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
