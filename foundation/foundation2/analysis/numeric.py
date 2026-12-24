import numpy as np


def matrix():
    data_matrix = np.arange(100).reshape(10, 10)
    center = data_matrix[3:7, 3:7].copy()
    data_matrix[data_matrix > 75] = 0
    # 整数数组不能原地写回小数，先转换类型再原地缩放。
    data_matrix = data_matrix.astype(float)
    data_matrix *= 0.8
    position = np.unravel_index(np.argmax(data_matrix), data_matrix.shape)
    return center, data_matrix, data_matrix.max(), position


def distances(points_A, points_B):
    delta = points_A[:, None, :] - points_B[None, :, :]
    distance_matrix = np.sqrt((delta**2).sum(axis=2))
    return (
        distance_matrix,
        distance_matrix.min(axis=1),
        np.where(np.any(distance_matrix < 20, axis=0))[0],
    )


def sample(seed=2026):
    np.random.seed(seed)
    points_A = np.random.randint(0, 101, size=(5, 2))
    points_B = np.random.randint(0, 101, size=(8, 2))
    return points_A, points_B, *distances(points_A, points_B)


def logistic(x, L=1, k=1, x0=0):
    return L / (1 + np.exp(-k * (x - x0)))


def filters(seed=2026):
    np.random.seed(seed)
    grayscale_image = np.random.randint(0, 256, size=(200, 300))
    color_image = np.stack([grayscale_image] * 3, axis=-1)
    sepia_matrix = np.array(
        [[0.393, 0.769, 0.189], [0.349, 0.686, 0.168], [0.272, 0.534, 0.131]]
    )
    sepia = np.clip(color_image @ sepia_matrix.T, 0, 255)

    def saturate(rgb, alpha=1.5):
        L = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2])[
            :, :, None
        ]
        return np.clip(L + alpha * (rgb - L), 0, 255)

    # 等通道灰度的饱和度不变，所以再用复古色作对照。
    saturated = saturate(color_image)
    enhanced = saturate(sepia)
    border = color_image.astype(float)
    ramp = np.linspace(0, 1, 20)[None, :, None]
    border[:, :20] *= ramp
    border[:, -20:] = border[:, -20:] * (1 - ramp) + 255 * ramp
    return color_image, sepia, saturated, enhanced, border
