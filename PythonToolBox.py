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
        geometry_type = arcpy.Parameter(
            displayName= 'Geometry Type',
            name = "define_geometry_type",
            datatype = "GPString",
            parameterType = "Required",
            direction = "Input"
        )

        geometry_type.filter.type = "ValueList"
        geometry_type.filter.list = ['Point','Multipoint','Polyline','Polygon']
        geometry_type.enabled = False
        params = [input_feature_class, output_workspace, geometry_type]
        return params

    def isLicensed(self):
        """Set whether the tool is licensed to execute."""
        return True

    def updateParameters(self, parameters):
        """Modify the values and properties of parameters before internal
        validation is performed.  This method is called whenever a parameter
        has been changed."""
        if parameters[0].value:
            desc = arcpy.Describe(parameters[0].value)
            shape_type = desc.shapeType.lower()

            if shape_type == 'point':
                parameters[2].value = 'Point'
            elif shape_type == 'multipoint':
                parameters[2].value = 'Multipoint'
            elif shape_type == 'polyline':
                parameters[2].value = 'Polyline'
            elif shape_type == 'polygon':
                parameters[2].value = 'Polygon'
        elif parameters[0].altered:
            parameters[2].value = None
        return

    def updateMessages(self, parameters):
        """Modify the messages created by internal validation for each tool
        parameter. This method is called after internal validation."""
        input_feature_class_path = parameters[0].valueAsText
        input_feature_class_itemcount = arcpy.management.GetCount(parameters[0])
        if input_feature_class_path:
            if not arcpy.Exists(input_feature_class_path):
                parameters[0].setErrorMessage(
                    'The selected feature class does not exist at location %s' %(input_feature_class_path)
                )
            if input_feature_class_itemcount == 0:
                parameters[0].setWarningMessage(
                    "The selected feature class doesn't contain any features"
                )
    
        return

    def execute(self, parameters, messages):
        """The source code of the tool."""
        return

    def postExecute(self, parameters):
        """This method takes place after outputs are processed and
        added to the display."""
        return
