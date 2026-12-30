from functools import reduce
from itertools import combinations
import math
from typing import Callable, Iterable
from enum import Flag


class Direction(Flag):
  NONE = 0
  UP = 1 << 0
  DOWN = 1 << 1
  LEFT = 1 << 2
  RIGHT = 1 << 3


def getRoomCoordinatesFromDirection(direction: Direction, roomSize: int) -> Iterable[tuple[int, int]]:
  roomMiddle = roomSize // 2

  if direction & Direction.UP:
    yield (0, roomMiddle)
  if direction & Direction.DOWN:
    yield (roomSize - 1, roomMiddle)
  if direction & Direction.LEFT:
    yield (roomMiddle, 0)
  if direction & Direction.RIGHT:
    yield (roomMiddle, roomSize - 1)


def invertDirection(direction: Direction) -> Direction:
  invertedDirection: Direction = Direction.NONE
  if direction & Direction.UP:
    invertedDirection |= Direction.DOWN
  if direction & Direction.DOWN:
    invertedDirection |= Direction.UP
  if direction & Direction.LEFT:
    invertedDirection |= Direction.RIGHT
  if direction & Direction.RIGHT:
    invertedDirection |= Direction.LEFT

  return invertedDirection


def offsetToDirection(offset: tuple[int, int]) -> Direction:
  result: Direction = Direction.NONE
  if offset[0] > 0:
    result |= Direction.DOWN
  if offset[0] < 0:
    result |= Direction.UP
  if offset[1] > 0:
    result |= Direction.RIGHT
  if offset[1] < 0:
    result |= Direction.LEFT

  return result


def directionToOffsets(direction: Direction) -> Iterable[tuple[int, int]]:
  if direction & Direction.UP != Direction.NONE:
    yield (-1, 0)
  if direction & Direction.DOWN != Direction.NONE:
    yield (1, 0)
  if direction & Direction.LEFT != Direction.NONE:
    yield (0, -1)
  if direction & Direction.RIGHT != Direction.NONE:
    yield (0, 1)


def edgePointToDirection(point: tuple[int, int], len: int) -> Direction:
  if point[0] == 0:
    return Direction.UP
  if point[0] == len - 1:
    return  Direction.DOWN
  if point[1] == 0:
    return  Direction.LEFT
  if point[1] == len - 1:
    return  Direction.RIGHT

  raise "point is not on edge"


class Room:
  accesses: list[tuple[Direction, int]] = []
  recursive: list[list[str]] = []

  def __init__(self, accesses: list[tuple[Direction, int]], recursive: list[list[str]]):
    self.accesses = accesses
    self.recursive = recursive


def reconstructPath(cameFrom: dict[tuple[int, int], tuple[int, int]], current: tuple[int, int]) -> tuple[tuple[int, int]]:
  result = [current]
  while current in cameFrom.keys():
    current = cameFrom[current]
    result.append(current)

  return tuple(result)


def aStarSearch(start: tuple[int, int], goal: tuple[int, int], guessFrom: Callable[[tuple[int, int]], float], neighbours: Callable[[tuple[int, int], tuple[int, int] | None], tuple[tuple[int, int]]], neighbourDistance: Callable[[tuple[int, int] | None, tuple[int, int], tuple[int, int]], float]) -> tuple[float, tuple[tuple[int, int]]]:
  openSet: set[tuple[int, int]] = set([start])
  cameFrom: dict[tuple[int, int], tuple[int, int]] = {}
  gScore: dict[tuple[int, int], float] = {}
  gScore[start] = 0
  fScore: dict[tuple[int, int], float] = {}
  fScore[start] = guessFrom(start)

  while len(openSet) > 0:
    currentScore = math.inf
    current = None
    for node in openSet:
      if fScore[node] < currentScore:
        currentScore = fScore[node]
        current = node

    if current == goal:
      return (currentScore, reconstructPath(cameFrom, current))

    openSet.remove(current)
    for neighbour in neighbours(current, cameFrom.get(current, None)):
      distance = neighbourDistance(cameFrom.get(current, None), current, neighbour)
      tentativeGScore = gScore[current] + distance
      if tentativeGScore < gScore.get(neighbour, math.inf):
        cameFrom[neighbour] = current
        gScore[neighbour] = tentativeGScore
        fScore[neighbour] = tentativeGScore + guessFrom(neighbour)
        if not openSet.issuperset(set([neighbour])):
          openSet.add(neighbour)

  return (-1, None)


def getMundaneNeighbours(point: tuple[int, int], room: list[list[str]]) -> tuple[tuple[int, int]]:
  if room[point[0]][point[1]] == "#":
    return ()

  neighbours = []
  if point[0] + 1 < len(room) and room[point[0] + 1][point[1]] == ".":
    neighbours.append((point[0] + 1, point[1]))
  if point[0] - 1 >= 0 and room[point[0] - 1][point[1]] == ".":
    neighbours.append((point[0] - 1, point[1]))
  if point[1] + 1 < len(room[point[0]]) and room[point[0]][point[1] + 1] == ".":
    neighbours.append((point[0], point[1] + 1))
  if point[1] - 1 >= 0 and room[point[0]][point[1] - 1] == ".":
    neighbours.append((point[0], point[1] - 1))

  return tuple(neighbours)


def getMundaneAccesses(room: list[list[str]]) -> list[tuple[Direction, int]]:
  accesses: list[Direction] = []
  for direction in [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]:
    coordinate = next(getRoomCoordinatesFromDirection(direction, len(room)))
    if room[coordinate[0]][coordinate[1]] == ".":
      accesses.append(direction)

  weightedAcceses = []
  for [startDirection, endDirection] in combinations(accesses, 2):
    start = next(getRoomCoordinatesFromDirection(startDirection, len(room)))
    end = next(getRoomCoordinatesFromDirection(endDirection, len(room)))
    guessFrom = lambda point: abs(point[0] - end[0]) + abs(point[1] - end[1])
    neighbours = lambda point, _: getMundaneNeighbours(point, room)
    distance = lambda _1, _2, _3: 1
    (pathLength, _) = aStarSearch(start, end, guessFrom, neighbours, distance)
    if pathLength > 0:
      weightedAcceses.append((startDirection | endDirection, pathLength + 1))

  return weightedAcceses


def readRooms(inputList: list[str]) -> dict[str, Room]:
  result: dict[str, Room] = {}
  i = 0
  while i < len(inputList):
    roomId = inputList[i].strip().split("\"")[1]
    i += 2
    
    recursive = []
    while inputList[i].strip() != "":
      recursive.append(list(inputList[i].strip()))
      i += 1
    i += 1

    mundane = []
    while i < len(inputList) and inputList[i].strip() != "":
      mundane.append(list(inputList[i].strip()))
      i += 1
    i += 2

    result[roomId] = Room(getMundaneAccesses(mundane), recursive)

  return result


def recursiveBuildRooms(rooms: dict[str, Room]) -> dict[str, list[list[Room]]]:
  result = {}
  for [id, room] in rooms.items():
    builtRoom = []
    for line in room.recursive:
      builtLine = []
      for r in line:
        builtLine.append(rooms[r])

      builtRoom.append(builtLine)

    result[id] = builtRoom

  return result


def getNeighbours(room: list[list[Room]], point: tuple[int, int], previous: tuple[int, int] | None) -> tuple[tuple[int, int]]:
  result = []
  entranceDirection = offsetToDirection((previous[0] - point[0], previous[1] - point[1])) if previous != None else edgePointToDirection(point, len(room))
  exitDirections = reduce(
    lambda acc, value: acc | value,
    map(
      lambda access: access[0] ^ entranceDirection,
      filter(
        lambda access: access[0] & entranceDirection != Direction.NONE,
        room[point[0]][point[1]].accesses
      )
    ),
    Direction.NONE
  )

  for offset in directionToOffsets(exitDirections):
    offsetPoint = (point[0] + offset[0], point[1] + offset[1])
    if offsetPoint[0] < 0 or offsetPoint[0] >= len(room) or offsetPoint[1] < 0 or offsetPoint[1] >= len(room):
      continue

    matchingNeighbourConnections = filter(lambda direction: direction & invertDirection(offsetToDirection(offset)) != Direction.NONE, map(lambda access: access[0], room[offsetPoint[0]][offsetPoint[1]].accesses))
    if next(matchingNeighbourConnections, None) != None:
      result.append(offsetPoint)

  return tuple(result)


def getDistance(entrance: Direction, startRoom: Room, exit: Direction) -> int:
  accessDirectionMatch = entrance | exit
  for access in startRoom.accesses:
    if access[0] == accessDirectionMatch:
      return access[1]

  return None


def getNeighbourDistance(room: list[list[Room]], previous: tuple[int, int] | None, start: tuple[int, int], end: tuple[int, int]) -> int:
  entranceDirection = offsetToDirection((previous[0] - start[0], previous[1] - start[1])) if previous != None else edgePointToDirection(start, len(room))
  return getDistance(entranceDirection, room[start[0]][start[1]], offsetToDirection((end[0] - start[0], end[1] - start[1])))


def findShortestPath(room: list[list[Room]], start: tuple[int, int], exit: tuple[int, int]) -> int:
  guessFrom = lambda point: abs(point[0] - exit[0]) + abs(point[1] - exit[1])
  neighbours = lambda point, previous: getNeighbours(room, point, previous)
  distance = lambda previous, start, end: getNeighbourDistance(room, previous, start, end)

  [pathLength, path] = aStarSearch(start, exit, guessFrom, neighbours, distance)
  if pathLength == -1:
    return -1
  
  exitRoom = path[0]
  beforeExitRoom = path[1]
  exitDirection = edgePointToDirection(exitRoom, len(room))

  return pathLength + getDistance(offsetToDirection((beforeExitRoom[0] - exitRoom[0], beforeExitRoom[1] - exitRoom[1])), room[exitRoom[0]][exitRoom[1]], exitDirection)


def getRecursiveRoomAccesses(rooms: dict[str, list[list[Room]]]) -> dict[str, tuple[tuple[int, int, int, int, int]]]:
  result = {}
  for [roomId, roomMap] in rooms.items():
    accesses: list[tuple[int, int]] = []
    for direction in [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]:
      coordinate: tuple[int, int] = next(getRoomCoordinatesFromDirection(direction, len(roomMap)))
      if next(filter(lambda roomDirection: roomDirection & direction != Direction.NONE, map(lambda access: access[0], roomMap[coordinate[0]][coordinate[1]].accesses)), None) != None:
        accesses.append(direction)
  
    weightedAcceses = []
    for [startDirection, endDirection] in combinations(accesses, 2):
      start = next(getRoomCoordinatesFromDirection(startDirection, len(roomMap)))
      end = next(getRoomCoordinatesFromDirection(endDirection, len(roomMap)))
      pathLength = findShortestPath(roomMap, start, end)
      if pathLength > 0:
        weightedAcceses.append((startDirection | endDirection, pathLength))
    
    result[roomId] = weightedAcceses

  return result


rooms = readRooms(open("input.txt").readlines())
for _ in range(8):
  recursiveRooms = recursiveBuildRooms(rooms)
  roomAccesses = getRecursiveRoomAccesses(recursiveRooms)
  for key in rooms.keys():
    rooms[key] = Room(roomAccesses[key], rooms[key].recursive)

room = recursiveBuildRooms(rooms)["T"]
print(findShortestPath(room, (len(room) // 2, 0), (len(room) // 2, len(room) - 1)) - 1)