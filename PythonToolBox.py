# -*- coding: utf-8 -*-

import arcpy
import os

"""
Dieses Tool überprüft eine Feature Class auf grundlegende Datenqualitätsprobleme. 
Es gibt Informationen über die Feature Class, das räumliche Bezugssystem und die Felder aus. 
Außerdem werden die Anzahl der Nullwerte und leeren Strings in den Feldern gezählt und ausgegeben.

"""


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
        checks_to_perform = arcpy.Parameter( #User kann auswählen welche Checks durchgeführt werden sollen
            displayName = 'Checks to Perform',
            name = 'checks_to_perform',
            datatype = "GPString",
            parameterType = 'Optional',
            direction = 'Input',
            multiValue = True
            )
        define_min_value = arcpy.Parameter( #User kann min Werte definieren für numerische Felder
            displayName = 'Define min values',
            name = 'define_min',
            datatype = 'GPLong',
            parameterType= 'Optional',
            direction = 'Input',
        )
        define_max_value = arcpy.Parameter( #User kann max Werte definieren für numerische Felder
            displayName = 'Define max values',
            name = 'define_max',
            datatype = 'GPLong',
            parameterType= 'Optional',
            direction = 'Input',
        )

        define_min_date = arcpy.Parameter( #User defined min Date value
            displayName = 'Define minimum date',
            name = 'define_min_date',
            datatype = 'GPDate',
            parameterType = 'Optional',
            direction = 'Input'
        )   

        define_max_date = arcpy.Parameter( #User defined max Date value
            displayName = 'Define maximum date',
            name = 'define_max_date',
            datatype = 'GPDate',
            parameterType = 'Optional',
            direction = 'Input'
        )  
        define_string_length = arcpy.Parameter( #User defined max String length
            displayName = 'Define maximum string length',
            name = 'define_max_string',
            datatype = 'GPLong',
            parameterType= 'Optional',
            direction = 'Input'
        )

        geometry_type.filter.type = "ValueList"
        geometry_type.filter.list = ['Point','Multipoint','Polyline','Polygon'] #Defniert welche Werte parameter geometry_type haben kann
        check_mapping = {
            "Check for Null values": "null_check",
            "Check for empty strings": "empty_strings",
            "Check for negativ numeric values": "negativ_values",
            "Check numeric minimum/ maximum": "min_max_values",
            "Check a date range": "date_range",
            "Check string length": "string_length"
        }
        checks_to_perform.filter.type = "ValueList"
        checks_to_perform.filter.list = list(check_mapping.keys()) #Definiert welche Werte parameter checks_to_perform haben kann
        define_min_value.enabled = False #Deaktiviert die Parameter für min/max Werte und min/max date
        define_max_value.enabled = False
        define_min_date.enabled = False
        define_max_date.enabled = False
        define_string_length.enabled = False

        #Seems to be only available in arcgis 3.6
        #define_min_date.controlCLSID = '{499BF343-569C-4B2B-864B-742C602C33FE}'
        #define_max_date.controlCLSID = '{499BF343-569C-4B2B-864B-742C602C33FE}'
        params = [input_feature_class, output_workspace, geometry_type,checks_to_perform, define_min_value, define_max_value, define_min_date, define_max_date, define_string_length] #Sammelt alle Parameter
        return params

    def isLicensed(self):
        """Set whether the tool is licensed to execute."""
        return True

    def updateParameters(self, parameters):
        """Modify the values and properties of parameters before internal
        validation is performed.  This method is called whenever a parameter
        has been changed."""
        if parameters[0].value:
            desc = arcpy.Describe(parameters[0].valueAsText)
            shape_type = desc.shapeType.lower()

            if shape_type == 'point':
                parameters[2].value = 'Point'
            elif shape_type == 'multipoint':
                parameters[2].value = 'Multipoint'
            elif shape_type == 'polyline':
                parameters[2].value = 'Polyline'
            elif shape_type == 'polygon':
                parameters[2].value = 'Polygon'

        if parameters[3].altered:
            try:
                selected_checks = parameters[3].values
                if "Check numeric minimum/ maximum" in selected_checks:
                    parameters[4].enabled = True
                    parameters[5].enabled = True
                else:
                    parameters[4].enabled = False
                    parameters[5].enabled = False

                if "Check a date range" in selected_checks:
                    parameters[6].enabled = True
                    parameters[7].enabled = True
                else:
                    parameters[6].enabled = False
                    parameters[7].enabled = False

                if "Check string length" in selected_checks:
                    parameters[8].enabled = True
                else:
                    parameters[8].enabled = False
            except: 
                pass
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
            if arcpy.Describe(parameters[0].valueAsText).shapeType.lower() == 'multipatch':
                parameters[0].setErrorMessage(
                    '3D shape types are not supported in this tool.'
                )
           
            elif int(arcpy.management.GetCount(input_feature_class_path)[0]) == 0:
                parameters[0].setWarningMessage(
                    "The selected feature class doesn't contain any features"
                )
    
        return

    def execute(self, parameters, messages):
        """The source code of the tool."""
        report_messages = [] #Liste für die Nachrichten die in die Report Datei geschrieben werden
        def log_message(message): #Funktion die nachrichten in die liste added und auch in die Meldungen "postet"
            arcpy.AddMessage(message)
            report_messages.append(message)


        #Zuerst initialisierung der Variablen und Dictionaries die für die Checks benötigt werden
        check_mapping = {
            "Check for Null values": "null_check",
            "Check for empty strings": "empty_strings",
            "Check for negativ numeric values": "negativ_values",
            "Check numeric minimum/ maximum": "min_max_values",
            "Check a date range": "date_range",
            "Check string length": "string_length"
        }
        #Selected Checks werden durch short names ersetzt um die Checks später einfacher zu identifizieren
        selected_checkers = parameters[3].values #Liste der ausgewählten Checks
        selected_checkers_short = []
        #Use the dictionary to map the selected checks to their corresponding functions
        for check in selected_checkers:
            selected_checkers_short.append(check_mapping[check])

        
        input_feature_class_path = parameters[0].valueAsText #Pfad zur ausgewählten Featureklasse
        description_feature_class = arcpy.Describe(input_feature_class_path)
        spatial_ref = description_feature_class.spatialReference
        list_of_fields = arcpy.ListFields(input_feature_class_path) #returned eine Liste mit Field objekten

        #General Feature Class Infos
        feature_class_name = description_feature_class.name
        feature_class_geometry_type = description_feature_class.shapeType
        feature_class_featurecount = int(arcpy.management.GetCount(input_feature_class_path)[0]) #Gibt ein Arcpy Objekt zurück nicht direkt ein integer deshalb noch [0]

        #Spatial Reference System Infos
        spatial_ref_name = spatial_ref.name
        spatial_ref_type = spatial_ref.type
        spatial_ref_code = spatial_ref.factoryCode #for example LV95

        #Initiale Ausgabe von Informationen über die Feature Class, das räumliche Bezugssystem und die Felder
        #### Feature Class Information
        log_message("---- FEATURE CLASS INFORMATION ----")
        log_message("Feature Class Name: {}".format(feature_class_name))
        log_message("Feature Class Geometry Type: {}".format(feature_class_geometry_type))
        log_message("Feature Class Feature Count: {}".format(feature_class_featurecount))
        ####Spatial Reference Information
        log_message("--- Spatial Reference Information ---")
        log_message("Spatial Reference Name: {}".format(spatial_ref_name))
        log_message("Spatial Reference Type: {}".format(spatial_ref_type))
        log_message("Spatial Reference Code: {}".format(spatial_ref_code))

        ##### Field Information
        log_message("---- FIELD INFORMATION ----")
        field_names_short = [] # OID + first 3 Fields as overview
        field_names_long = [] # All fields names excluding geometry and OID fields
        field_attribute_check = {} #Filled with dictionary for each field
        field_types = {} #Dictionary to look up a field type based on a retrieved name
        oid_field = None #Platzhalter für das ObjektID field
        for field in list_of_fields: #Durch alle Fields iterieren
            if field.type == 'OID':
                oid_field = field.name #Definiert ObjektID Feld
            if field.type not in ('Geometry','OID'):
                field_names_long.append(field.name) #Hängt alle fields die nicht vom System sind an die Liste

                #Initialisierung vom Dictionary
                field_attribute_check[field.name] = {} 
                field_types[field.name] = field.type
                #Key mit fieldnamen muss initialisiert werden um KeyError in nächste zeile zu vermeiden
                field_attribute_check[field.name]['null_values'] = 0
                field_attribute_check[field.name]['empty_strings'] = 0
                field_attribute_check[field.name]['negativ_values'] = 0
                field_attribute_check[field.name]['min_values'] = 0
                field_attribute_check[field.name]['max_values'] = 0
                field_attribute_check[field.name]['date_range_min'] = 0
                field_attribute_check[field.name]['date_range_max'] = 0
                field_attribute_check[field.name]['string_length'] = 0


                if len(field_names_short)<3: #Kontrolliert dass nur 3 attribut namen in die Liste gehen.
                    field_names_short.append(field.name)

            log_message("Field Name: {}".format(field.name))
            log_message("Field Type: {}".format(field.type))
            log_message("Field Length: {}".format(field.length))
            log_message("Field Alias: {}".format(field.aliasName))
            log_message("Field Is Nullable: {}".format(field.isNullable))
            log_message("Field Default Value: {}".format(field.defaultValue))
            log_message("------------------------------")

        field_names_short = [oid_field] + field_names_short 
            
        count = 0
        with arcpy.da.SearchCursor(input_feature_class_path,field_names_short) as cursor: #Search cursor mit 3 fields + OID
            #Search Cursor returniert ein iterierbares Object aus Tuples (je ein tuple pro Row)
            for row in cursor:
                if count > 2: #Nur 3 iterationen zulassen
                    break
                for i in range(len(field_names_short)):
                    log_message("Field Name: {} | Field Value: {}".format(field_names_short[i],row[i]))
                log_message("------------------------------")
                count += 1
        with arcpy.da.SearchCursor(input_feature_class_path,field_names_long) as cursor: #Cursor object mit allen eigenen Fields (-OID,Geometry)
            for row in cursor:
                for i in range(len(field_names_long)):
                    if 'null_check' in selected_checkers_short: #Wenn der Check für Nullwerte ausgewählt wurde
                                                if row[i] is None: #Null values finden und zähler im dicitonary erhöhen
                                                    field_attribute_check[field_names_long[i]]['null_values'] += 1 
                    if row[i] is not None: 
                        if 'empty_strings' in selected_checkers_short: #Wenn der Check für leere Strings ausgewählt wurde
                            if field_types[field_names_long[i]] == 'String' and row[i].strip(' ') == '': #Empty Strings finden und zähler im dicitonary erhöhen
                                field_attribute_check[field_names_long[i]]['empty_strings'] += 1
                        if 'negativ_values' in selected_checkers_short: #Wenn der Check für negative Werte ausgewählt wurde
                            if field_types[field_names_long[i]] in ('Integer','SmallInteger','Single','Double') and row[i] < 0: #Negative Werte finden und zähler im dicitonary erhöhen
                                field_attribute_check[field_names_long[i]]['negativ_values'] += 1
                        if 'min_max_values' in selected_checkers_short: #Wenn der Check für min/max Werte ausgewählt wurde
                            if field_types[field_names_long[i]] in ('Integer','SmallInteger','Single','Double'):
                                if parameters[4].value is not None and row[i] < parameters[4].value: #Min Wert Check
                                    field_attribute_check[field_names_long[i]]['min_values'] += 1
                                if parameters[5].value is not None and row[i] > parameters[5].value: #Max Wert Check
                                    field_attribute_check[field_names_long[i]]['max_values'] += 1
                        if 'date_range' in selected_checkers_short: #Wenn der Check für min/max Date ausgewählt wurde
                            if field_types[field_names_long[i]] == 'Date':
                                if parameters[6].value is not None and row[i] < parameters[6].value: #Min Date Check
                                    field_attribute_check[field_names_long[i]]['date_range_min'] += 1
                                if parameters[7].value is not None and row[i] > parameters[7].value: #Max Date Check
                                    field_attribute_check[field_names_long[i]]['date_range_max'] += 1
                        if 'string_length' in selected_checkers_short: #Wenn der Check für String Length ausgewählt wurde
                            if field_types[field_names_long[i]] == 'String':
                                if parameters[8].value is not None and len(row[i]) > parameters[8].value: #Max String Length Check
                                    field_attribute_check[field_names_long[i]]['string_length'] += 1

        log_message("---- CHECK RESULTS ----")
        for field_name, checks in field_attribute_check.items():
            log_message("Field Name: {}".format(field_name))
            for check_name, count in checks.items():
                if check_name in selected_checkers_short: #Nur die ausgewählten Checks ausgeben
                    log_message("Check: {} | Count: {}".format(check_name, count))
                elif 'min_max_values' in selected_checkers_short and check_name in ('min_values','max_values'):
                    log_message("Check: {} | Count: {}".format(check_name, count))
                elif 'date_range' in selected_checkers_short and check_name in ('date_range_min','date_range_max'):
                    log_message("Check: {} | Count: {}".format(check_name, count))
            log_message("------------------------------")
       

        #Definition des output/log files basierend auf Userinputordner/workspace
        output_workspace = parameters[1].valueAsText
        output_file = os.path.join(output_workspace, "message_log.txt")

        with open(output_file, "w") as f:#schreibt das log file basierend auf den messages in der Liste
            for message in report_messages:
                f.write(message + "\n")

        return

    def postExecute(self, parameters):
        """This method takes place after outputs are processed and
        added to the display."""
        return
