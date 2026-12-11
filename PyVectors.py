from math import sqrt, sin, cos
# -------------------------------------------------------------------------------------------------------------------
class Vector:
##### -------------------------------------------------------------------------------------------------------------------
    def __init__(self, x:float|int, y:float|int, z:float|int):
        self.__x = x
        self.__y = y
        self.__z = z
        self.magnitude = sqrt(self.__x**2 + self.__y**2 + self.__z**2)
        self.__normalize__()
##### -------------------------------------------------------------------------------------------------------------------
    def __normalize__(self):
        d = sqrt(self.__x**2 + self.__y**2 + self.__z**2)
        if d>0:
            self.__x = self.__x/d
            self.__y = self.__y/d
            self.__z = self.__z/d
        else:
            self.__x = 0
            self.__y = 0
            self.__z = 0
##### -------------------------------------------------------------------------------------------------------------------
    def __calculateMagnitude__(self):
        self.magnitude = sqrt(self.__x**2 + self.__y**2 + self.__z**2)
##### -------------------------------------------------------------------------------------------------------------------
    def setMagnitude(self, m:float):
        if m<0:
            self.__x*=-1
            self.__y*=-1
            self.__z*=-1
        self.magnitude = abs(m)
    def getMagnitude(self):
        return self.magnitude
##### -------------------------------------------------------------------------------------------------------------------
    def getComponents(self):
        return (self.__x*self.magnitude, self.__y*self.magnitude, self.__z*self.magnitude)
##### -------------------------------------------------------------------------------------------------------------------
    def getNormalizedComponents(self):
        return (self.__x, self.__y, self.__z)
##### -------------------------------------------------------------------------------------------------------------------
    def scale(self, x:float):
        self.magnitude*=x
        return self
##### -------------------------------------------------------------------------------------------------------------------
    def add(self, vector:tuple[float|int, float|int, float|int]):
        self.__x = self.__x * self.magnitude + vector[0]
        self.__y = self.__y * self.magnitude + vector[1]
        self.__z = self.__z * self.magnitude + vector[2]
        self.__calculateMagnitude__()
        self.__normalize__()
##### -------------------------------------------------------------------------------------------------------------------
    def __copy__(self):
        return Vector(self.__x*self.magnitude, self.__y*self.magnitude, self.__z*self.magnitude)
# -------------------------------------------------------------------------------------------------------------------
def getReflectedVector(v1:Vector, v2:Vector):
    v = v1.__copy__()
    v.scale(-1.0)
    r = v2.__copy__()
    r.scale(2*dotProduct(v1, v2)/dotProduct(v2, v2))
    r.add(v.getComponents())
    return r
def getNormalizedVector(vector:Vector):
    c = vector.getNormalizedComponents()
    return Vector(c[0], c[1], c[2])
# -------------------------------------------------------------------------------------------------------------------
class Vert:
##### -------------------------------------------------------------------------------------------------------------------
    def __init__(self, x:float|int, y:float|int, z:float|int):
        self.x = x
        self.y = y
        self.z = z
##### -------------------------------------------------------------------------------------------------------------------
    def rotateAroundPoint(self, rotation:tuple[float|int, float|int, float|int], vert:tuple[float|int, float|int, float|int] = (0, 0, 0)):
        self.x-=vert[0]
        self.y-=vert[1]
        self.z-=vert[2]

        y=self.y
        z=self.z
        self.y = (y * cos(rotation[0]) - z * sin(rotation[0]))
        self.z = (y * sin(rotation[0]) + z * cos(rotation[0]))

        x = self.x
        z = self.z
        self.x = (x*cos(rotation[1]) - z*sin(rotation[1]))
        self.z = (x*sin(rotation[1]) + z*cos(rotation[1]))

        x = self.x
        y = self.y
        self.x = (x*cos(rotation[2]) - y*sin(rotation[2]))
        self.y = (x*sin(rotation[2]) + y*cos(rotation[2]))

        self.x+=vert[0]
        self.y+=vert[1]
        self.z+=vert[2]
##### -------------------------------------------------------------------------------------------------------------------
    def transform(self, vector:Vector):
        self.x += vector.getComponents()[0]
        self.y += vector.getComponents()[1]
        self.z += vector.getComponents()[2]
##### -------------------------------------------------------------------------------------------------------------------
    def getTransformed(self, vector:Vector):
        x = self.x+vector.getComponents()[0]
        y = self.y+vector.getComponents()[1]
        z = self.z+vector.getComponents()[2]
        return Vert(x,y,z)
##### -------------------------------------------------------------------------------------------------------------------
    def to2d(self, focus:float|int):
        if round(self.z, 3)<=0 or focus<=0:
            return None
        d = 1/self.z
        return (focus*self.x*d, focus*self.y*d)
##### -------------------------------------------------------------------------------------------------------------------
    def toTuple(self) -> tuple[int|float, int|float, int|float]:
        return (self.x, self.y, self.z)
    def __str__(self) -> str:
        return f"({self.x}, {self.y}, {self.z})"
##### -------------------------------------------------------------------------------------------------------------------
    def __copy__(self):
        return Vert(self.x,self.y,self.z)
# -------------------------------------------------------------------------------------------------------------------
def getDist(p1:Vert, p2:Vert):
    return sqrt(pow(p1.x-p2.x, 2) + pow(p1.y-p2.y, 2) + pow(p1.z-p2.z, 2))
# -------------------------------------------------------------------------------------------------------------------
def crossProduct(v1:Vector, v2:Vector):
    x1 = v1.getComponents()[0]
    y1 = v1.getComponents()[1]
    z1 = v1.getComponents()[2]
    x2 = v2.getComponents()[0]
    y2 = v2.getComponents()[1]
    z2 = v2.getComponents()[2]
    return Vector(y1*z2 - z1*y2, z1*x2 - x1*z2, x1*y2 - y1*x2)
# -------------------------------------------------------------------------------------------------------------------
def dotProduct(v1:Vector, v2:Vector):
    s = 0
    for a in range(0, 3):
        s+=v1.getComponents()[a]*v2.getComponents()[a]
    return s
# -------------------------------------------------------------------------------------------------------------------
class Line:
##### -------------------------------------------------------------------------------------------------------------------
    def __init__(self, vert:Vert, vector:Vector):
        self.vert = vert
        self.vector = vector
##### -------------------------------------------------------------------------------------------------------------------
    def getClosestTo(self, vert:Vert):
        plane = Plane(vert, self.vector)
        v = plane.getIntersect(self)
        return v
# -------------------------------------------------------------------------------------------------------------------
class Plane:
##### -------------------------------------------------------------------------------------------------------------------
    def __init__(self, vert:Vert, normal:Vector):
        self.vert = vert
        self.normal = normal
        self.negativeNormal = self.normal.__copy__()
        self.negativeNormal.scale(-1.0)
##### -------------------------------------------------------------------------------------------------------------------
    def bounceVector(self, vector:Vector):
        v = getReflectedVector(vector, self.normal)
        v.scale(-1.0)
        return v
##### -------------------------------------------------------------------------------------------------------------------
    def getIntersect(self, line:Line):
        normal = self.normal.getComponents()
        v1 = line.vector.getComponents()
        p1 = line.vert
        dx = v1[0]
        dy = v1[1]
        dz = v1[2]

        a = normal[0]*self.vert.x + normal[1]*self.vert.y + normal[2]*self.vert.z
        divAll = normal[0]*v1[0] + normal[1]*v1[1] + normal[2]*v1[2]

        if dx == 0:
            x = p1.x
        else:
            x = (v1[0] * (a - normal[1]*p1.y - normal[2]*p1.z) + p1.x*normal[1]*v1[1] + p1.x*normal[2]*v1[2]) / divAll

        if dy == 0:
            y = p1.y
        else:
            y = (v1[1] * (a - normal[0]*p1.x - normal[2]*p1.z) + p1.y*normal[0]*v1[0] + p1.y*normal[2]*v1[2]) / divAll

        if dz == 0:
            z = p1.z
        else:
            z = (v1[2] * (a - normal[0]*p1.x - normal[1]*p1.y) + p1.z*normal[0]*v1[0] + p1.z*normal[1]*v1[1]) / divAll

        return Vert(x,y,z)
#### -------------------------------------------------------------------------------------------------------------------
    def pointOnSide(self, point:Vert):
        PosVert = self.vert.getTransformed(self.normal)
        NegVert = self.vert.getTransformed(self.negativeNormal)
        posDist = getDist(PosVert, point)
        negDist = getDist(NegVert, point)
        if posDist < negDist:
            return 1
        elif posDist > negDist:
            return -1
        else:
            return 0
##### -------------------------------------------------------------------------------------------------------------------
    def getNormal(self):
        return self.normal
    def isOnPlane(self, point:Vert):
        l = Line(point, self.normal)
        p = self.getIntersect(l)
        if round(getDist(point, p), 3) < 0.001:
            return True
        else: 
            return False
##### -------------------------------------------------------------------------------------------------------------------
    def __copy__(self):
        return Plane(self.vert,self.normal)
# -------------------------------------------------------------------------------------------------------------------
def planeFromVerts(vert1:Vert, vert2:Vert, vert3:Vert):
    v1 = Vector(vert2.x - vert1.x, vert2.y - vert1.y, vert2.z - vert1.z)
    v2 = Vector(vert3.x - vert1.x, vert3.y - vert1.y, vert3.z - vert1.z)
    normal = crossProduct(v1, v2)
    return Plane(vert1, normal)
