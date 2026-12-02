import functools

def calculateDistance(program: str) -> int:
  waypoints = {
    "r": 0,
    "o": 1,
    "y": 2,
    "g": 3,
    "b": 4,
    "v": 5,
  }
  
  distance = 0
  location = "r"
  for instruction in program:
    distance += waypoints[instruction] - waypoints[location]
    if (waypoints[instruction] - waypoints[location] <= 0):
      distance += 6
    location = instruction
  return distance


def calculateMax(program: str) -> str:
  instructionsCount = {
    "r": 0,
    "o": 0,
    "y": 0,
    "g": 0,
    "b": 0,
    "v": 0,
  }

  for instruction in program:
    instructionsCount[instruction] += 1

  max = ""
  for instruction in "rvbgyo":
    max += instruction * instructionsCount[instruction]

  return max


input = open("input.txt").readline().strip()
print(calculateDistance(input))
print(calculateDistance(calculateMax(input)))