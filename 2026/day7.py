from z3 import *


def buildSolver(locations: Iterable[str]) -> Solver:
  solver = Solver()
  for location in locations:
    [location, condition] = location.split(" is ")
    locationX = Real(location + "-x")
    locationY = Real(location + "-y")

    if condition.find("at") != -1:
      [x, y] = map(int, condition.split("at ")[1].split(","))
      solver.add(locationX == x)
      solver.add(locationY == y)
      continue

    if condition.find("from") != -1:
      [offset, fromLocation] = condition.split(" from ")
      [offsetX, offsetY] = map(int, offset.split(","))
      fromX = Real(fromLocation + "-x")
      fromY = Real(fromLocation + "-y")
      solver.add(locationX == fromX + offsetX)
      solver.add(locationY == fromY + offsetY)
      continue

    [value1, value2] = condition.split("between ")[1].split(" and ")
    value1X = Real(value1 + "-x")
    value1Y = Real(value1 + "-y")
    value2X = Real(value2 + "-x")
    value2Y = Real(value2 + "-y")
    solver.add(locationX == (value1X + value2X) / 2)
    solver.add(locationY == (value1Y + value2Y) / 2)

  return solver


solver = buildSolver(map(lambda line: line.strip(), open("input.txt").readlines()))
solver.check()
model = solver.model()
print(str(model[Real("SHOVEL-x")]) + "," + str(model[Real("SHOVEL-y")]))
print(str(model[Real("X-x")]) + "," + str(model[Real("X-y")]))