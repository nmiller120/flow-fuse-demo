def handleData(inputData, timestampField, valueField):
	"""
	Ensures that the data is in a supported format by
		performing a series of checks on the data and
		converting the data if needed.
		
	Args:
		inputData: List or Dataset of time series data.
		timestampField: Name of the column/key containing the timestamps.
		valueField: Name of the column/key containing the values.
	
	Returns:
		An object containing the results of the checks and 
			the data, which may have been converted (dataset
			to list and/or java.util.Date to unixtime ms).
	"""	
	# Flag to denote whether input data is a dataset.
	inputDataWasDS = False
	
	# See if data is a dataset.
	if isDataset(inputData):
		# Set flag since input data is a dataset.
		inputDataWasDS = True
		
		# Get the headers of the dataset and create a set.
		columnHeaders = system.dataset.getColumnHeaders(inputData)
		columnHeadersSet = set(columnHeaders)
		
		# Create list and set containing timestamp and value field.
		expectedFields = [timestampField, valueField]
		expectedFieldsSet = set(expectedFields)
		
		# Ensure that the dataset contains the expected fields.
		if expectedFieldsSet.issubset(columnHeadersSet):
			# Import java.util.Date to check the column at timestampField.
			from java.util import Date
			
			# If length of column headers is greater than 2, then filter the dataset
			# so that it only contains the timestamp and value columns.
			if len(columnHeaders) > 2:
				inputData = system.dataset.filterColumns(inputData, expectedFields)
			
			# Check to see if the timestamp column is a supported type.
			timestampColumnType = inputData.getColumnType(inputData.getColumnIndex(timestampField))
			if timestampColumnType not in [int, long, float, Date]:
				return {'canRenderChart': False, 'reason': "The '{timestampField}' column is not of type unixtime (ms) or java.util.Date. \
					It's type is {timestampColumnType}.".format(timestampField = timestampField, timestampColumnType = timestampColumnType)}
			
			# Convert the dataset to list.
			data = convertToList(inputData, timestampField, valueField)
		else:
			# Dataset does not contain the expected columns.
			missingColumns = expectedFieldsSet.difference(columnHeadersSet)

			return {'canRenderChart': False, 'reason': "The '{timestampField}' column and '{valueField}' column were not found in dataset.".format( \
				timestampField = timestampField, valueField = valueField) if len(missingColumns) > 1 else \
				"The '{columnName}' was column not found in dataset.".format(columnName = missingColumns.pop())}
				
	elif inputData == None:
		return {'canRenderChart': False, 'reason': 'Data is null. It must be a list or Dataset.'}
	else:
		data = inputData
	
	# Set timestampField to default if null.
	if timestampField == None:
		timestampField = 't_stamp'
		
	# Set valueField to default if null.
	if valueField == None:
		valueField = 'value'
	
	# Check the structure of the data.
	structureResults = validateStructure(data, timestampField, valueField, inputDataWasDS)
	
	if structureResults['canRenderChart'] == True:
		# Data passed the structure checks.
		# Check the dates in the data.
		datesResults = validateDates(data, timestampField, valueField, inputDataWasDS)
		
		return datesResults
	else:
		# Data did not pass the structure checks.
		return structureResults
	
def validateStructure(data, timestampField, valueField, inputDataWasDS):
	"""
	Performs a series of checks on the structure of the data.
		
	Args:
		data: List or Dataset of time series data.
		timestampField: Name of the column/key containing the timestamps.
		valueField: Name of the column/key containing the values.
		inputDataWasDS: Flag denoting whether input data was a dataset.
	
	Returns:
		An object containing the results of the checks.
	"""	
	# Make sure data is a list. If input data was a dataset and we made it here, then we know it is already a list.
	if inputDataWasDS == False and not exchange.simple_rectangle_chart.helper.isList(data):
		return {'canRenderChart': False, 'reason': 'Data is not a list or Dataset. It is a {dataType}.'.format(dataType = type(data))}
	
	# Make sure data is not empty. If so, set reason to empty.
	if len(data) == 0:
		return {'canRenderChart': False, 'reason': ''}
		
	# If input data was a dataset and we made it here, then we know that it has the expected column names.
	if inputDataWasDS == False:	
		# Make sure that the keys of every data row contain the expected data field names.
		correctRow = set([valueField, timestampField])
		incorrectRows = [index for index, row in enumerate(data) if not correctRow.issubset(set(row.keys()))]
			
		if len(incorrectRows) > 0:
			return {'canRenderChart': False, 'reason': "The following data rows are missing one or both of the requried fields (timestampField = '{timestampField}', \
			valueField = '{valueField}'): {incorrectRows}".format(timestampField = timestampField, valueField = valueField, incorrectRows = incorrectRows)}
	
	# Data structure passed the checks.	
	return {'canRenderChart': True}
	
def validateDates(data, timestampField, valueField, inputDataWasDS):
	"""
	Performs a series of checks on the dates in the data,
		and ensures that all all of the timestamps are unixtime.
		
	Args:
		data: List or Dataset of time series data.
		timestampField: Name of the column/key containing the timestamps.
		valueField: Name of the column/key containing the values.
		inputDataWasDS: Flag denoting whether input data was a dataset.
	
	Returns:
		An object containing the results of the checks and 
			the data, which may have been converted (from
			java.util.Date to unixtime ms).
	"""	
	# Make sure that there are no null dates.
	nullDateRows = [index for index, row in enumerate(data) if row[timestampField] == None]
		
	if len(nullDateRows) > 0:
		return {'canRenderChart': False, 'reason': 'The timestamp of the following rows are null: {nullDateRows}'.format(nullDateRows = nullDateRows)}
	
	# If input data was a dataset and we are here, then already verified that timestampField column is of a supported date type.
	if inputDataWasDS == False:
		# Make sure that the timestamps of every row are unixtime or java.util.Date.
		unsupportedDateTypeRows = [index for index, row in enumerate(data) if not exchange.simple_rectangle_chart.helper.isUnixtimeOrDate(row[timestampField])]
		
		if len(unsupportedDateTypeRows) > 0:
			return {'canRenderChart': False, 'reason': 'The timestamp of the following rows are not unixtime (ms) or java.util.Date: {unsupportedDateTypeRows}'.format(unsupportedDateTypeRows = unsupportedDateTypeRows)}
		
	# If any of the timestamps are java.util.Date, then convert them to unixtime.
	data = [{valueField: row[valueField], timestampField: exchange.simple_rectangle_chart.helper.ensureUnixtime(row[timestampField])} for row in data]	
	
	# Make sure that timestamp of every row is greater than or equal to the timestamp of the previous row.
	endGreaterRows = [index for index in range(1, len(data)) if data[index - 1][timestampField] > data[index][timestampField]]
				
	if len(endGreaterRows) > 0:
		return {'canRenderChart': False, 'reason': 'The timestamp is less than the end date of the previous entry in the following rows: {endGreaterRows}'.format(endGreaterRows = endGreaterRows)}
	
	# Dates in data passed the checks.
	return {'canRenderChart': True, 'data': data}

def convertToList(dataset, timestampField, valueField):
	"""
	Converts a Dataset to a list.
		
	Args:
		dataset: Dataset to be converted.
		timestampField: Name of the column/key containing the timestamps.
		valueField: Name of the column/key containing the values.
	
	Returns:
		A list containing the data in the dataset.
	"""	
	# Create the list to hold the data.
	dataList = []
	
	# Get the info from each row of the dataset and add to the list.
	for x in range(dataset.getRowCount()):
		row = {timestampField: dataset.getValueAt(x, timestampField), valueField: dataset.getValueAt(x, valueField)}
		dataList.append(row)
	
	return dataList	
	
def isDataset(value):
	"""
	Checks to see if value is a dataset.
		
	Args:
		value: Value to check.
	
	Returns:
		Boolean indicating whether value is a dataset or not.
	"""	
	# Import Dataset to check to see if data is a Dataset.
	from com.inductiveautomation.ignition.common import Dataset
	
	# See if it is a dataset and return the result.
	return Dataset.isInstance(value)