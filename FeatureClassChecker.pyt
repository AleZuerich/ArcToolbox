# -*- coding: utf-8 -*-

import arcpy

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
        input_feature_class = arcpy.Parameter( #Hier kann der User den Path zu der Feature Class definieren
            displayName = 'Input Feature Class',
            name = "input_Class",
            datatype = 'DEFeatureClass',
            parameterType = 'Required',
            direction = 'Input')
        output_workspace = arcpy.Parameter( #User definiert den Output ordner 
            displayName = 'Output Workspace',
            name = 'output_workspace',
            datatype = 'DEWorkspace',
            parameterType = 'Required',
            direction = 'Input')
        geometry_type = arcpy.Parameter( #Stellt den geometrie Typ der feature class dar. 
            displayName= 'Geometry Type',
            name = "define_geometry_type",
            datatype = "GPString",
            parameterType = "Required",
            direction = "Input"
        )

        geometry_type.filter.type = "ValueList"
        geometry_type.filter.list = ['Point','Multipoint','Polyline','Polygon'] #Defniert welche Werte parameter geometry_type haben kann
        geometry_type.enabled = False #Parameter ist nicht enabled heisst user kann in nicht manuell verändert (Wird später dynamisch gesetzt)
        params = [input_feature_class, output_workspace, geometry_type] #Sammelt alle Parameter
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
        
        if input_feature_class_path:
            if not arcpy.Exists(input_feature_class_path):
                parameters[0].setErrorMessage(
                    'The selected feature class does not exist at location %s' %(input_feature_class_path)
                )
            if arcpy.Describe(parameters[0].value).shapeType.lower() == 'multipatch':
                parameters[0].setErrorMessage(
                    '3D shape types are not supported in this tool.'
                )
           
            elif int(arcpy.management.GetCount(parameters[0])[0]) == 0:
                parameters[0].setWarningMessage(
                    "The selected feature class doesn't contain any features"
                )
    
        return

    def execute(self, parameters, messages):
        """The source code of the tool."""
        description_feature_class = arcpy.Describe(parameters[0])
        spatial_ref = description_feature_class.spatialReference
        list_of_fields = arcpy.ListFields(parameters[0])

        #General Feature Class Infos
        feature_class_name = description_feature_class.name
        feature_class_geometry_type = description_feature_class.shapeType
        feature_class_featurecount = int(arcpy.management.GetCount(parameters[0])[0])

        #Spatial Reference System Infos
        spatial_ref_name = spatial_ref.name
        spatial_ref_type = spatial_ref.type
        spatial_ref_code = spatial_ref.factoryCode

        #### Feature Class Information
        arcpy.AddMessage("---- FEATURE CLASS INFORMATION ----")
        arcpy.AddMessage("Feature Class Name: {}".format(feature_class_name))
        arcpy.AddMessage("Feature Class Geometry Type: {}".format(feature_class_geometry_type))
        arcpy.AddMessage("Feature Class Feature Count: {}".format(feature_class_featurecount))
        ####Spatial Reference Information
        arcpy.AddMessage("--- Spatial Reference Information ---")
        arcpy.AddMessage("Spatial Reference Name: {}".format(spatial_ref_name))
        arcpy.AddMessage("Spatial Reference Type: {}".format(spatial_ref_type))
        arcpy.AddMessage("Spatial Reference Code: {}".format(spatial_ref_code))

        ##### Field Information
        arcpy.AddMessage("---- FIELD INFORMATION ----")
        field_names = []
        oid_field = None
        for field in list_of_fields:
            if field.type == 'OID':
                oid_field = field.name
            if field.type not in ('Geometry','OID'):
                if len(field_names)<4:
                    field_names.append(field.name)
            arcpy.AddMessage("Field Name: {}".format(field.name))
            arcpy.AddMessage("Field Type: {}".format(field.type))
            arcpy.AddMessage("Field Length: {}".format(field.length))
            arcpy.AddMessage("Field Alias: {}".format(field.aliasName))
            arcpy.AddMessage("Field Is Nullable: {}".format(field.isNullable))
            arcpy.AddMessage("Field Default Value: {}".format(field.defaultValue))
            arcpy.AddMessage("------------------------------")

        field_names = [oid_field] + field_names 
            
        count = 0
        with arcpy.da.SearchCursor(parameters[0],field_names) as cursor:
            for row in cursor:
                if count > 2:
                    break
                for i in range(len(field_names)):
                    arcpy.AddMessage("Field Name: {} | Field Value: {}".format(field_names[i],row[i]))
                arcpy.AddMessage("------------------------------")
                count += 1

        return

    def postExecute(self, parameters):
        """This method takes place after outputs are processed and
        added to the display."""
        return
