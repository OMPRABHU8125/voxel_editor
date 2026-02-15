class Scene:
    def __init__(self):
        self.voxels = []

    def add(self, voxel):
        for v in self.voxels:
            if v.x == voxel.x and v.y == voxel.y and v.depth == voxel.depth:
                return
        self.voxels.append(voxel)

    def remove_at(self, x, y, threshold=30):
        for v in self.voxels:
            if abs(v.x - x) < threshold and abs(v.y - y) < threshold:
                self.voxels.remove(v)
                return True
        return False

