def merge_sort(array):
	if len(array) <= 1:
		return array
	mid = len(array) // 2
	left = merge_sort(array[:mid])
	right = merge_sort(array[mid:])
	return merge(left, right)
def merge(left, right):
	result = []
	i = j = 0
	while i < len(left) and j < len(right):
		if left[i] <= right[j]:
			result.append(left[i])
			i += 1
		else:
			result.append(right[j])
			j += 1
	result.extend(left[i:])
	result.extend(right[j:])
	return result
def binary_search(array, target):
	low, high = 0, len(array) - 1
	while low <= high:
		mid = (low + high) // 2
		if array[mid] == target:
			print("Element trouvé en index:",mid)
			return mid
		elif array[mid] < target:
			low = mid + 1
		else:
			high = mid - 1
	print("Votre élément n'était pas dans le tableau")
	return -1
def main():
	valeurs = list(map(int, input("Entrez des nombres séparés par des espaces : ").split()))
	binary_search(merge_sort(valeurs), int(input("Chercher un élément du tableau")))


