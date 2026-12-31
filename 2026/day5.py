from itertools import product


def handleButton(button: str, value: int) -> int:
  if button == "bksp":
    return value // 10

  if button == "oct":
    return int(oct(value)[2:])

  if button.find("->") != -1:
    buttonParts = button.split("->")
    return int(str(value).replace(buttonParts[0], buttonParts[1]))

  if button[0] == "/":
    return value // int(button[1:])

  if button[0] == "*":
    return value * int(button[1:])

  return value * 10 + int(button)


def findAllDistinct(buttons: list[str]) -> set[int]:
  unique = set([0])
  numbersToCheck = set([0])
  while len(numbersToCheck) > 0:
    value = numbersToCheck.pop()
    for button in buttons:
      newValue = handleButton(button, value)
      if newValue >= 10000:
        continue

      if newValue in unique:
        continue

      unique.add(newValue)
      numbersToCheck.add(newValue)

  return unique


buttons = list(map(lambda button: button[1:-1], open("input.txt").readline().strip().split(" ")))
uniqueNumbers: set[int] = set([0])
for combination in product(buttons, repeat=3):
  value = 0
  for button in combination:
    value = handleButton(button, value)

  uniqueNumbers.add(value)

print(sum(uniqueNumbers))
print(sum(findAllDistinct(buttons)))