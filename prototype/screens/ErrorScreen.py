#!/usr/bin/python
# -*- coding: latin-1 -*-

from kivy.uix.screenmanager import Screen
from kivy.app import App


class ErrorScreen(Screen):

    def on_enter(self):
        self.ids.error.text = App.get_running_app().error
