def getStatusMap(statusMap, state):
	for elem in statusMap:
		if elem["value"] == state:
			return elem
	return None