from PyVectors import *
from PyGraphics import *
from math import acos, pi, tan

class FaceSplitError(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(self.message)
# -------------------------------------------------------------------------------------------------------------------
class Texture:
##### -------------------------------------------------------------------------------------------------------------------
    def __init__(self, color:tuple[int, int, int], roughness:float = 0, transparency:float = 0, c:float = 1):
        self.color = color
        self.transparency = transparency
        self.roughness = roughness
        self.c = c
# -------------------------------------------------------------------------------------------------------------------
class Edge:
##### -------------------------------------------------------------------------------------------------------------------
    def __init__(self, vert1:Vert, vert2:Vert):
        self.vert1 = vert1
        self.vert2 = vert2
##### -------------------------------------------------------------------------------------------------------------------
    def toVec(self):
        return Vector(self.vert1.x-self.vert2.x, self.vert1.y-self.vert2.y, self.vert1.z-self.vert2.z)
##### -------------------------------------------------------------------------------------------------------------------
    def isInBounds(self, vert:Vert):
        xmax = max(self.vert1.x, self.vert2.x)
        ymax = max(self.vert1.y, self.vert2.y)
        zmax = max(self.vert1.z, self.vert2.z)
        xmin = min(self.vert1.x, self.vert2.x)
        ymin = min(self.vert1.y, self.vert2.y)
        zmin = min(self.vert1.z, self.vert2.z)
        if xmin <= vert.x <= xmax and ymin <= vert.y <= ymax and zmin <= vert.z <=zmax:
            return True
        else:
            return False
##### -------------------------------------------------------------------------------------------------------------------
    def rotateAroundPoint(self, rotation:tuple[float|int, float|int, float|int], vert:tuple[float|int, float|int, float|int] = (0, 0, 0)):
        self.vert1.rotateAroundPoint(rotation, vert)
        self.vert2.rotateAroundPoint(rotation, vert)
##### -------------------------------------------------------------------------------------------------------------------
    def goesThroughPoint(self, point:tuple[float|int, float|int, float|int] | Vert = (0, 0, 0)):
        if type(point) == Vert:  
            plane = Plane(point, self.toVec())
            p = point
        elif type(point) == tuple:
            plane = Plane(Vert(point[0], point[1], point[2]), self.toVec())
            p = Vert(point[0], point[1], point[2])
        else:
            raise TypeError
        l = Line(self.vert1, self.toVec())
        cpoint = plane.getIntersect(l)
        if self.isInBounds(cpoint) and getDist(cpoint, p)<=0.001:
            return True
        return False
##### -------------------------------------------------------------------------------------------------------------------
    def getPointFromX(self, x:float|int):
        dx = self.vert1.x - self.vert2.x
        dy = self.vert1.y - self.vert2.y
        dz = self.vert1.z - self.vert2.z
        if dx == 0:
            return None
        else:
            y = ( (dy/dx) * (x - self.vert1.x) ) + self.vert1.y
            z = ( (dz/dx) * (x - self.vert1.x)) + self.vert1.z
            return Vert(x, y, z)
##### -------------------------------------------------------------------------------------------------------------------
    def getPointFromY(self, y:float|int):
        dx = self.vert1.x - self.vert2.x
        dy = self.vert1.y - self.vert2.y
        dz = self.vert1.z - self.vert2.z
        if dy == 0:
            return None
        else:
            x = ( (dx/dy) * (y - self.vert1.y) ) + self.vert1.x
            z = ( (dz/dy) * (y - self.vert1.y)) + self.vert1.z
            return Vert(x, y, z)
##### -------------------------------------------------------------------------------------------------------------------
    def getPointFromZ(self, z:float|int):
        dx = self.vert1.x - self.vert2.x
        dy = self.vert1.y - self.vert2.y
        dz = self.vert1.z - self.vert2.z
        if dz == 0:
            return None
        else:
            y = ( (dy/dz) * (z - self.vert1.z) ) + self.vert1.y
            x = ( (dx/dz) * (z - self.vert1.z)) + self.vert1.x
            return Vert(x, y, z)
##### -------------------------------------------------------------------------------------------------------------------
    def __copy__(self):
        return Edge(self.vert1.__copy__(), self.vert2.__copy__())
# -------------------------------------------------------------------------------------------------------------------
class Face:
##### -------------------------------------------------------------------------------------------------------------------
    def __init__(self, vert1:Vert, vert2:Vert, vert3:Vert, texture:Texture, invertNormal:bool = False):
        self.vert1 = vert1
        self.vert2 = vert2
        self.vert3 = vert3
        if invertNormal:
            self.vert2 = vert3
            self.vert3  =vert2
        self.edge1 = Edge(self.vert1, self.vert2)
        self.edge2 = Edge(self.vert2, self.vert3)
        self.edge3 = Edge(self.vert3, self.vert1)
        self.plane = planeFromVerts(self.vert1, self.vert2, self.vert3)
        self.normal = self.plane.getNormal()
        self.texture = texture
##### -------------------------------------------------------------------------------------------------------------------
    def rotateAroundPoint(self, rotation:tuple[float|int, float|int, float|int], vert:tuple[float|int, float|int, float|int] = (0, 0, 0)):
        self.vert1.rotateAroundPoint(rotation, vert)
        self.vert2.rotateAroundPoint(rotation, vert)
        self.vert3.rotateAroundPoint(rotation, vert)
        self.calculatePlane()
##### -------------------------------------------------------------------------------------------------------------------
    def calculatePlane(self):
        self.plane = planeFromVerts(self.vert1, self.vert2, self.vert3)
        self.normal = self.plane.getNormal()
##### -------------------------------------------------------------------------------------------------------------------
    def getTransformed(self, vector:Vector):
        v1 = self.vert1.getTransformed(vector)
        v2 = self.vert2.getTransformed(vector)
        v3 = self.vert3.getTransformed(vector)
        return Face(v1, v2, v3, self.texture)
##### -------------------------------------------------------------------------------------------------------------------
    def transform(self, vector:Vector):
        v1 = self.vert1.transform(vector)
        v2 = self.vert2.transform(vector)
        v3 = self.vert3.transform(vector)
        self.calculatePlane()
##### -------------------------------------------------------------------------------------------------------------------
    def getClosestTo(self, vert:Vert = Vert(0, 0, 0)):
        points = [self.vert1, self.vert2, self.vert3]
        v = self.plane.getIntersect(Line(vert, self.normal))
        if isOnFace(v, self):
            points.append(v)

        vec1 = self.edge1.toVec()
        vec2 = self.edge2.toVec()
        vec3 = self.edge3.toVec()
        v1 = Line(self.edge1.vert1, vec1).getClosestTo(vert)
        v2 = Line(self.edge2.vert1, vec2).getClosestTo(vert)
        v3 = Line(self.edge3.vert1, vec3).getClosestTo(vert)
        if self.edge1.isInBounds(v1):
            points.append(v1)
        if self.edge2.isInBounds(v2):
            points.append(v2)
        if self.edge3.isInBounds(v3):
            points.append(v3)

        low = getDist(vert, points[0])
        point = points[0]
        for p in points:
            if getDist(vert, p) < low:
                low = getDist(vert, p)
                point = p
        return point
    def getCenter(self):
        return Vert((self.vert1.x+self.vert2.x+self.vert3.x)/3,
                    (self.vert1.y+self.vert2.y+self.vert3.y)/3,
                    (self.vert1.z+self.vert2.z+self.vert3.z)/3)
    def goesThroughRenderPlane(self):
        zvals = [self.vert1.z, self.vert2.z, self.vert3.z]
        return (zvals[0]<=0 or zvals[1]<=0 or zvals[2]<=0) and (zvals[1]>=0 or zvals[2]>=0 and zvals[3]>=0)
##### -------------------------------------------------------------------------------------------------------------------
    def render(self, focus:int|float):
        plane = Plane(Vert(0, 0, 0.1), Vector(0, 0, 1))
        points = []
        for e in [self.edge1, self.edge2, self.edge3]:
            p1 = e.vert1.to2d(focus)
            p2 = e.vert2.to2d(focus)
            if p1 is None and p2 is None:
                continue
            if p1 is None:
                p1 = plane.getIntersect(Line(e.vert1, e.toVec())).to2d(focus)
            if p2 is None:
                p2 = plane.getIntersect(Line(e.vert1, e.toVec())).to2d(focus)
            points.append(p1)
            points.append(p2)
        return points
##### -------------------------------------------------------------------------------------------------------------------    
    def getVertByEdges(self, edge1:int, edge2:int):
        if (edge1 == 1 and edge2 == 2) or (edge1 == 2 and edge2 == 1):
            return self.vert2
        elif (edge1 == 1 and edge2 == 3) or (edge1 == 3 and edge2 == 1):
            return self.vert1
        elif (edge1 == 2 and edge2 == 3) or (edge1 == 3 and edge2 == 2):
                return self.vert3
        return None
##### -------------------------------------------------------------------------------------------------------------------
    def splitFace(self, plane:Plane):
        splane = self.plane
        snormlist = splane.getNormal().getNormalizedComponents()
        normlist = plane.getNormal().getNormalizedComponents()
        snorm = Vector(snormlist[0], snormlist[1], snormlist[2])
        norm = Vector(normlist[0], normlist[1], normlist[2])
        if dotProduct(snorm, norm)<=0.001:
            raise FaceSplitError("Cannot split face with same normal as plane used for split.")
        points = []
        edgepoints = []
        jeremy = None
        for e in [self.edge1, self.edge2, self.edge3]:
            try:
                point = plane.getIntersect(Line(e.vert1, e.toVec()))
                if e.goesThroughPoint(point):
                    points.append(point)
                    if len(edgepoints) == 0:
                        edgepoints.append(e.vert1)
                        edgepoints.append(e.vert2)
                    else:
                        if e.vert1 in edgepoints:
                            edgepoints.remove(e.vert1)
                            edgepoints.append(e.vert2)
                    
            except:
                pass
        
        
        
##### -------------------------------------------------------------------------------------------------------------------
    def __copy__(self):
        return Face(self.vert1.__copy__(), self.vert2.__copy__(), self.vert3.__copy__(), self.texture)
# -------------------------------------------------------------------------------------------------------------------
class Camera:
##### -------------------------------------------------------------------------------------------------------------------
    def __init__(self, x:float|int = 0, y:float|int = 0, z:float|int = 0, rotX:float|int = 0, rotY:float|int = 0, rotZ:float|int = 0, focalDist:float|int = 1000):
        self.pos = (x, y, z)
        self.rot = (rotX, rotY, 0)
        self.focus = focalDist
##### -------------------------------------------------------------------------------------------------------------------
    def setPos(self, pos:tuple[float|int, float|int, float|int]):
        self.pos = pos
##### -------------------------------------------------------------------------------------------------------------------
    def setRot(self, rot:tuple[float|int, float|int, float|int]):
        self.rot = rot
##### -------------------------------------------------------------------------------------------------------------------
    def move(self, vector:Vector):
        self.pos = (self.pos[0]+vector.getComponents()[0], self.pos[1]+vector.getComponents()[1], self.pos[2]+vector.getComponents()[2])
##### -------------------------------------------------------------------------------------------------------------------
    def rotate(self, x:float = 0, y:float = 0, z:float = 0):
        self.rot = (self.rot[0]+x, self.rot[1]+y, self.rot[2]+z)
    def getRUF(self):
        f = Vert(0, 0, 1)
        r = Vert(1, 0, 0)
        u = Vert(0, 1, 0)
        for v in [f, r, u]:
            v.rotateAroundPoint((-self.rot[1], -self.rot[0], -self.rot[2]))
        fVec = Vector(f.x, f.y, f.z)
        rVec = Vector(r.x, r.y, r.z)
        uVec = Vector(u.x, u.y, u.z)
        return (rVec, uVec, fVec)

# -------------------------------------------------------------------------------------------------------------------
class Mesh:
##### -------------------------------------------------------------------------------------------------------------------
    def __init__(self, faces:list[Face], center:tuple[float|int, float|int, float|int]|None = None):
        self.faces = faces

        self.verts = []
        for f in self.faces:
            if not f.vert1 in self.verts:
                self.verts.append(f.vert1)
            if not f.vert2 in self.verts:
                self.verts.append(f.vert2)
            if not f.vert3 in self.verts:
                self.verts.append(f.vert3)

        self.rotation = (0, 0, 0)
        if center is None:
            sumX = sumY = sumZ = 0
            for v in self.verts:
                sumX += v.x
                sumY += v.y
                sumZ += v.z
            self.center = Vert(sumX / len(self.verts), sumY / len(self.verts), sumZ / len(self.verts))
        elif type(center) == tuple:
            self.center = Vert(center[0], center[1], center[2])
        else:
            raise TypeError(f"\"center\" should be \"{None}\" or \"{tuple[float|int, float|int, float|int]}\". Recieved {center}.")
        self.verts.append(self.center)
##### -------------------------------------------------------------------------------------------------------------------
    def rotateAroundPoint(self, rotation:tuple[float|int, float|int, float|int], point:tuple[float|int, float|int, float|int]):
        p = point
        for v in self.verts:
            v.rotateAroundPoint(rotation, p)
##### -------------------------------------------------------------------------------------------------------------------
    def rotate(self, rotation:tuple[float|int, float|int, float|int]):
        self.rotation = (self.rotation[0] + rotation[0], self.rotation[1] + rotation[1], self.rotation[2] + rotation[2])
##### -------------------------------------------------------------------------------------------------------------------
    def transform(self, vector:Vector):
        for f in self.faces:
            f.transform(vector)
##### -------------------------------------------------------------------------------------------------------------------
    def getRotatedFaces(self) -> list[Face]:
            faces = []
            for f in self.faces:
                faces.append(f.__copy__())
            for face in faces:
                face.rotateAroundPoint(self.rotation, [self.center.x, self.center.y, self.center.z])
            return faces
##### -------------------------------------------------------------------------------------------------------------------
    def __copy__(self):
        fCopy = []
        for f in self.faces:
            fCopy.append(f.__copy__())
        return Mesh(fCopy)
# -------------------------------------------------------------------------------------------------------------------
def isOnFace(vert:Vert, face:Face):
    l = Line(vert, face.normal)
    v = face.plane.getIntersect(l)
    if getDist(vert, v)>0.001:
        return False

    plane1 = planeFromVerts(face.vert1, face.vert2, face.vert1.getTransformed(face.normal))
    plane2 = planeFromVerts(face.vert2, face.vert3, face.vert2.getTransformed(face.normal))
    plane3 = planeFromVerts(face.vert3, face.vert1, face.vert3.getTransformed(face.normal))
    side1 = plane1.pointOnSide(vert)
    side2 = plane2.pointOnSide(vert)
    side3 = plane3.pointOnSide(vert)

    s12 = side1*side2
    s23 = side2*side3
    s31 = side3*side1

    if s12 >= 0 and s23 >=0 and s31 >=0:
        return True
    else:
        return False
# -------------------------------------------------------------------------------------------------------------------
def getColEF(edge:Edge, face:Face):
    v = face.plane.getIntersect(Line(edge.vert1, edge.toVec()))
    xmin = min(edge.vert1.x, edge.vert2.x)
    ymin = min(edge.vert1.y, edge.vert2.y)
    zmin = min(edge.vert1.z, edge.vert2.z)
    xmax = max(edge.vert1.x, edge.vert2.x)
    ymax = max(edge.vert1.y, edge.vert2.y)
    zmax = max(edge.vert1.z, edge.vert2.z)
    if v is not None and v.x<=xmax and v.y<=ymax and v.z<=zmax and v.x>=xmin and v.y>=ymin and v.z>=zmin and isOnFace(v, face):
        return v
    else:
        return None
# -------------------------------------------------------------------------------------------------------------------
def getColsFF(face1:Face, face2:Face):
    v = []
    for vert in [getColEF(face1.edge1, face2),
                 getColEF(face1.edge2, face2),
                 getColEF(face1.edge3, face2),
                 getColEF(face2.edge1, face1),
                 getColEF(face2.edge2, face1),
                 getColEF(face2.edge3, face1)]:
        if not vert is None:
            v.append(vert)
    return v
# -------------------------------------------------------------------------------------------------------------------
class Light:
##### -------------------------------------------------------------------------------------------------------------------
    def __init__(self, vert:Vert, intensity:float):
        self.vert = vert
        self.intensity = intensity
# -------------------------------------------------------------------------------------------------------------------
class Shader:
    def run(self, screen:Screen, faces:list[Face], lights:list[Light], focus:float|int):
        pass
class BaseShader(Shader):
    def __init__(self, minBrightness:float = 0.05):
        self.lowLight = minBrightness
    def run(self, screen:Screen, faces:list[Face], lights:list[Light], focus:float|int):
        faceDistList:list[tuple[Face, float]] = []
        for face in faces:
            center = face.getCenter()
            if dotProduct(getNormalizedVector(face.plane.getNormal()), getNormalizedVector(Vector(center.x, center.y, center.z)))<=0:
                faceDistList.append(( face, getDist( face.getClosestTo(), Vert(0, 0, 0) ) ))
        
        orderedFaces:list[tuple[Face, float]] = []
        while len(faceDistList)>0:
            target = faceDistList[0]
            for fdTuple in faceDistList:
                if fdTuple[1] < target[1]:
                    target = fdTuple
            faceDistList.remove(target)
            lightSum = 0
            for light in lights:
                fCenter = target[0].getCenter().toTuple()
                lVec = getNormalizedVector(Vector(fCenter[0]-light.vert.x, fCenter[1]-light.vert.y, fCenter[2]-light.vert.z))
                nVec = getNormalizedVector(target[0].plane.getNormal())
                angle = acos((dotProduct(lVec, nVec)))-pi/2
                intensity = ((angle/pi)*(1-self.lowLight))+self.lowLight
                if intensity<self.lowLight:
                    intensity = self.lowLight
                lightSum += intensity
            if len(lights) == 0:
                orderedFaces.append((target[0], 1))
            elif lightSum<1:
                orderedFaces.append((target[0], lightSum))
            else:
                orderedFaces.append((target[0], 1))
        orderedFaces.reverse()
        screenSize = (screen.screen.winfo_width(), screen.screen.winfo_height())
        for faceLightTuple in orderedFaces:
            color = faceLightTuple[0].texture.color
            color = (int(faceLightTuple[0].texture.color[0]*faceLightTuple[1]),
                     int(faceLightTuple[0].texture.color[1]*faceLightTuple[1]),
                     int(faceLightTuple[0].texture.color[2]*faceLightTuple[1]))
            pointList = faceLightTuple[0].render(focus)
            if len(pointList)>2:
                transformedPoints:list[tuple[float, float]] = []
                for point in pointList:
                    transformedPoints.append((point[0]+screenSize[0]/2, point[1]+screenSize[1]/2))
                #print(f"color:{color} | hexaColor:#{rgbToHexadecimal(color)}")
                screen.canvas.create_polygon(transformedPoints, fill=f"#{rgbToHexadecimal(color)}", activewidth=0)
class EdgeShader(Shader):
    def __init__(self, minBrightness:float = 0.05):
            self.lowLight = minBrightness
    def run(self, screen:Screen, faces:list[Face], lights:list[Light], focus:float|int):
        screenSize = (screen.screen.winfo_width(), screen.screen.winfo_height())
        for face in faces:
            color = (255, 255, 255)
            pointList = face.render(focus)
            if len(pointList)>2:
                transformedPoints:list[tuple[float, float]] = []
                for point in pointList:
                    transformedPoints.append((point[0]+screenSize[0]/2, point[1]+screenSize[1]/2))
                for p in range(0, len(transformedPoints)):
                    screen.canvas.create_line(transformedPoints[p], transformedPoints[p-1], width=3, fill=f"#{rgbToHexadecimal(color)}")
# -------------------------------------------------------------------------------------------------------------------
class Scene:
##### -------------------------------------------------------------------------------------------------------------------
    def __init__(self, screen:Screen, meshes:list[Mesh], camera:Camera, lights:list[Light] = []):
        self.meshes = meshes
        self.camera = camera
        self.screen = screen
        self.lights = lights
##### -------------------------------------------------------------------------------------------------------------------
    def render(self, shader:Shader = BaseShader()):
        camrot = (self.camera.rot[1], self.camera.rot[0], self.camera.rot[2])
        campos = self.camera.pos
        camv = Vector(-campos[0], -campos[1], -campos[2])

        faces:list[Face] = []
        for mesh in self.meshes:
            facegroup = mesh.getRotatedFaces()
            for face in facegroup:
                face.transform(camv)
                face.rotateAroundPoint((0, camrot[1], 0), (0, 0, 0))
                face.rotateAroundPoint((camrot[0], 0, 0), (0, 0, 0))
                face.rotateAroundPoint((0, 0, camrot[2]), (0, 0, 0))
                faces.append(face)
        lights:list[Light] = []
        for light in self.lights:
            v = light.vert.getTransformed(camv)
            v.rotateAroundPoint((0, camrot[1], 0), (0, 0, 0))
            v.rotateAroundPoint((camrot[0], 0, 0), (0, 0, 0))
            v.rotateAroundPoint((0, 0, camrot[2]), (0, 0, 0))
            lights.append(Light(v, light.intensity))

        shader.run(self.screen, faces, lights, self.camera.focus)


def createRectPrism(size:float|int|tuple[float, float, float], pos:tuple[int, int, int] = (0, 0, 0), texture:Texture = Texture((255, 255, 255), 0, 0, 1)):
    if type(size) == tuple:
        s = size
    elif type(size) == float or type(size) == int:
        s = (size, size, size)
    else:
        s = (0, 0, 0)
    sx = s[0]/2
    sy = s[1]/2
    sz = s[2]/2
    t = texture
    vppp = Vert(sx, sy, sz)
    vppn = Vert(sx, sy, -sz)
    vpnp = Vert(sx, -sy, sz)
    vnpp = Vert(-sx, sy, sz)
    vnnp = Vert(-sx, -sy, sz)
    vnpn = Vert(-sx, sy, -sz)
    vpnn = Vert(sx, -sy, -sz)
    vnnn = Vert(-sx, -sy, -sz)
    for v in [vppp, vppn, vpnp, vnpp, vnnp, vnpn, vpnn, vnnn]:
        v.transform(Vector(pos[0], pos[1], pos[2]))
    faces = [
        Face(vppp, vpnp, vppn, t),
        Face(vppp, vppn, vnpp, t),
        Face(vppp, vnpp, vpnp, t),

        Face(vpnn, vppn, vpnp, t),
        Face(vpnn, vpnp, vnnn, t),
        Face(vpnn, vnnn, vppn, t),

        Face(vnnp, vpnp, vnpp, t),
        Face(vnnp, vnpp, vnnn, t),
        Face(vnnp, vnnn, vpnp, t),

        Face(vnpn, vnpp, vppn, t),
        Face(vnpn, vppn, vnnn, t),
        Face(vnpn, vnnn, vnpp, t),
    ]

    return Mesh(faces, pos)

def createSpheroid(size:float|int|tuple[float, float, float], pos:tuple[float, float, float] = (0, 0, 0), lon:int = 1, lat:int = 4, texture:Texture = Texture((255, 255, 255), 0, 0, 1)):
    if type(size) == tuple:
            s = size
    elif type(size) == float or type(size) == int:
        s = (size, size, size)
    else:
        s = (0, 0, 0)
    sx = s[0]/2
    sy = s[1]/2
    sz = s[2]/2

    yvals:list[float] = []
    avals:list[float] = []
    for n in range(1, lat-1):
        yvals.append( sy * sin( pi*(n/(lat-1)) - (pi / 2) ) )
    for n in range(1, lon+1):
        avals.append( (pi / 2) * (n / (lon + 1)))

    top = Vert(0, -sy, 0)
    bottom = Vert(0, sy, 0)
    pointlist:list[list[Vert]] = [[top]]
    for y in yvals:
        row:list[Vert] = []
        quarter:list[Vert] = []
        x1 = sx*sqrt(1 - (y*y)/(sx*sx))
        y1 = y
        z1 = 0
        row.append(Vert(x1, y1, z1))
        for a in avals:
            xa = sqrt( ((1 - (y*y)/(sy*sy)) * sx*sx * sz*sz ) / ( sx*sx * tan(a)*tan(a) + sz*sz ) )
            ya = y
            za = sz * sqrt(1 - ((y*y)/(sy*sy)) - ((xa*xa)/(sx*sx)))
            quarter.append(Vert(xa, ya, za))
        for v in quarter:
            row.append(v)
        x2 = 0
        y2 = y
        z2 = sz*sqrt(1 - (y*y)/(sz*sz))
        row.append(Vert(x2, y2, z2))
        quarter.reverse()
        for v in quarter:
            newv = v.getTransformed(Vector(0, 0, 0))
            newv.x *= -1
            row.append(newv)
        row.append(Vert(-x1, y1, z1))
        quarter.reverse()
        for v in quarter:
            newv = v.getTransformed(Vector(0, 0, 0))
            newv.x *= -1
            newv.z *= -1
            row.append(newv)
        row.append(Vert(x2, y2, -z2))
        quarter.reverse()
        for v in quarter:
            newv = v.getTransformed(Vector(0, 0, 0))
            newv.z *= -1
            row.append(newv)
        pointlist.append(row.copy())
    pointlist.append([bottom])
    for r in pointlist:
        for v in r:
            v.transform(Vector(pos[0], pos[1], pos[2]))
    faces:list[Face] = []
    for r in range(0, len(pointlist)-1):
        if r == 0:
            for p in range(0, len(pointlist[r+1])):
                if p != len(pointlist[r+1])-1:
                    faces.append(Face(pointlist[0][0], pointlist[1][p], pointlist[1][p+1], texture))
                else:
                    faces.append(Face(pointlist[0][0], pointlist[1][p], pointlist[1][0], texture))
        elif r == len(pointlist)-2:
            for p in range(0, len(pointlist[r])):
                if p != len(pointlist[r])-1:
                    faces.append(Face(pointlist[-1][0], pointlist[r][p+1], pointlist[r][p], texture))
                else:
                    faces.append(Face(pointlist[-1][0], pointlist[r][0], pointlist[r][p], texture))
        else:
            for p in range(0, len(pointlist[r])):
                if p != len(pointlist[r])-1:
                    faces.append(Face(pointlist[r][p], pointlist[r+1][p], pointlist[r+1][p+1], texture))
                    faces.append(Face(pointlist[r][p], pointlist[r][p-1], pointlist[r+1][p], texture))
                else:
                    faces.append(Face(pointlist[r][p], pointlist[r+1][p], pointlist[r+1][0], texture))
                    faces.append(Face(pointlist[r][p], pointlist[r][p-1], pointlist[r+1][p], texture))
    return Mesh(faces, pos)

        
            
        

    
    

    