# -*- coding: utf-8 -*-

import arcpy
print("ArcPy works!")
print(arcpy.GetInstallInfo())

class Toolbox:
    def __init__(self):
        """Define the toolbox (the name of the toolbox is the name of the
        .pyt file)."""
        self.label = "Toolbox"
        self.alias = "toolbox"

        # List of tool classes associated with this toolbox
        self.tools = [Tool]

    
class Tool:
    def __init__(self):
        """Define the tool (tool name is the name of the class)."""
        self.label = "Feature Class Checker"
        self.description = "A Tool that checks a feature class for basic data-quality issues"

    def getParameterInfo(self):
        """Define the tool parameters."""
        input_feature_class = arcpy.Parameter(
            displayName = 'Input Feature Class',
            name = "input_Class",
            datatype = 'DEFeatureClass',
            parameterType = 'Required',
            direction = 'Input')
        output_workspace = arcpy.Parameter(
            displayName = 'Output Workspace',
            name = 'output_workspace',
            datatype = 'DEWorkspace',
            parameterType = 'Required',
            direction = 'Input')

        
        params = [input_feature_class, output_workspace]
        return params

    def isLicensed(self):
        """Set whether the tool is licensed to execute."""
        return True

    def updateParameters(self, parameters):
        """Modify the values and properties of parameters before internal
        validation is performed.  This method is called whenever a parameter
        has been changed."""
        return

    def updateMessages(self, parameters):
        """Modify the messages created by internal validation for each tool
        parameter. This method is called after internal validation."""
        return

    def execute(self, parameters, messages):
        """The source code of the tool."""
        return

    def postExecute(self, parameters):
        """This method takes place after outputs are processed and
        added to the display."""
        return
