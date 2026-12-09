import numpy as np
import matplotlib.pyplot as plt

from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

from planners_core import GridMap, DijkstraPlanner
from starter_astar_student import StudentAStarPlanner


# ==========================================
# 1. 实验参数
# ==========================================

TRAP_MAP = [
    ".........",
    "S~~~~~~~G",
    "#########",
]

START = (1, 0)
GOAL = (1, 8)

WEIGHTS = [0.0, 1.0, 5.0]

# 地图颜色
TERRAIN_COLORS = {
    ".": "#F5F7FA",  # 普通道路
    "~": "#DFB477",  # 沼泽
    "#": "#343B45",  # 障碍物
    "S": "#F5F7FA",  # 起点背景
    "G": "#F5F7FA",  # 终点背景
}

START_COLOR = "#2563EB"
GOAL_COLOR = "#9333EA"

OPTIMAL_COLOR = "#159447"
NONOPTIMAL_COLOR = "#DC3545"
EXPANDED_COLOR = "#60A5FA"


# ==========================================
# 2. 绘制单张路径规划图
# ==========================================

def draw_path(ax, gmap, result, weight, optimal_cost):

    rows = len(TRAP_MAP)
    cols = len(TRAP_MAP[0])

    # 将字符地图转换为数值矩阵
    terrain_types = list(TERRAIN_COLORS.keys())

    terrain_index = {
        char: i
        for i, char in enumerate(terrain_types)
    }

    terrain_matrix = np.array([
        [terrain_index[char] for char in row]
        for row in TRAP_MAP
    ])

    cmap = ListedColormap([
        TERRAIN_COLORS[char]
        for char in terrain_types
    ])

    # 绘制地图背景
    ax.imshow(
        terrain_matrix,
        cmap=cmap,
        vmin=0,
        vmax=len(terrain_types) - 1,
        interpolation="nearest",
        origin="upper"
    )

    # 绘制扩展节点（如果结果对象提供）
    visited = getattr(result, "visited_order", None)

    if visited is not None:
        for r, c in visited:
            if (r, c) not in [START, GOAL]:
                rect = plt.Rectangle(
                    (c - 0.5, r - 0.5),
                    1,
                    1,
                    facecolor=EXPANDED_COLOR,
                    alpha=0.25,
                    edgecolor="none",
                    zorder=2
                )
                ax.add_patch(rect)

    # 显示每个可通行格子的地形代价
    for r in range(rows):
        for c in range(cols):

            char = TRAP_MAP[r][c]

            if char not in ["#", "S", "G"]:

                cost = gmap.move_cost((r, c))

                ax.text(
                    c,
                    r - 0.30,
                    f"{cost:g}",
                    ha="center",
                    va="center",
                    fontsize=9,
                    color="#64748B",
                    zorder=3
                )

    # 判断是否为最优路径
    is_optimal = (
        result.found
        and abs(result.cost - optimal_cost) < 1e-6
    )

    path_color = (
        OPTIMAL_COLOR
        if is_optimal
        else NONOPTIMAL_COLOR
    )

    # 绘制实际规划路径
    if result.found:

        path = result.path

        path_x = [point[1] for point in path]
        path_y = [point[0] for point in path]

        # 白色描边，提高路径辨识度
        ax.plot(
            path_x,
            path_y,
            color="white",
            linewidth=7,
            solid_capstyle="round",
            zorder=4
        )

        # 彩色路径
        ax.plot(
            path_x,
            path_y,
            color=path_color,
            linewidth=3.5,
            marker="o",
            markersize=6,
            solid_capstyle="round",
            zorder=5
        )

    # 绘制起点
    ax.scatter(
        START[1],
        START[0],
        s=450,
        color=START_COLOR,
        edgecolors="white",
        linewidths=1.5,
        zorder=6
    )

    ax.text(
        START[1],
        START[0],
        "S",
        color="white",
        fontsize=12,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=7
    )

    # 绘制终点
    ax.scatter(
        GOAL[1],
        GOAL[0],
        s=450,
        color=GOAL_COLOR,
        edgecolors="white",
        linewidths=1.5,
        zorder=6
    )

    ax.text(
        GOAL[1],
        GOAL[0],
        "G",
        color="white",
        fontsize=12,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=7
    )

    # 设置网格线
    ax.set_xticks(
        np.arange(-0.5, cols, 1),
        minor=True
    )

    ax.set_yticks(
        np.arange(-0.5, rows, 1),
        minor=True
    )

    ax.grid(
        which="minor",
        color="#94A3B8",
        linewidth=0.8
    )

    ax.set_xticks(np.arange(cols))
    ax.set_yticks(np.arange(rows))

    ax.tick_params(
        which="minor",
        bottom=False,
        left=False
    )

    ax.set_xlabel("Column")
    ax.set_ylabel("Row")

    ax.set_xlim(-0.5, cols - 0.5)
    ax.set_ylim(rows - 0.5, -0.5)

    ax.set_aspect("equal")

    # 设置标题
    if weight == 0:
        algorithm = "Dijkstra"
    elif weight == 1:
        algorithm = "Standard A*"
    else:
        algorithm = "Weighted A*"

    if result.found:
        status = (
            "Optimal"
            if is_optimal
            else "Non-optimal"
        )
    else:
        status = "No path found"

    ax.set_title(
        f"{algorithm} (w = {weight:.1f})"
        f"  |  {status}",
        fontsize=13,
        fontweight="bold",
        color=path_color,
        pad=10
    )

    # 显示实验指标
    ax.text(
        0.5,
        -0.27,
        f"Cost: {result.cost:.1f}"
        f"     Steps: {result.steps}"
        f"     Expanded: {result.expanded_count}",
        transform=ax.transAxes,
        ha="center",
        va="center",
        fontsize=11,
        fontweight="medium"
    )


# ==========================================
# 3. 绘制三种算法的对比图
# ==========================================

def visualize_results(gmap, results, optimal_cost):

    fig, axes = plt.subplots(
        3,
        1,
        figsize=(12, 10)
    )

    fig.patch.set_facecolor("white")

    fig.suptitle(
        "Weighted A* Path Planning Comparison",
        fontsize=20,
        fontweight="bold",
        y=0.98
    )

    for ax, weight in zip(axes, WEIGHTS):

        draw_path(
            ax,
            gmap,
            results[weight],
            weight,
            optimal_cost
        )

    # 公共图例
    legend_elements = [

        Patch(
            facecolor=TERRAIN_COLORS["."],
            edgecolor="#94A3B8",
            label="Normal terrain"
        ),

        Patch(
            facecolor=TERRAIN_COLORS["~"],
            label="Swamp"
        ),

        Patch(
            facecolor=TERRAIN_COLORS["#"],
            label="Obstacle"
        ),

        Patch(
            facecolor=EXPANDED_COLOR,
            alpha=0.25,
            label="Expanded node"
        ),

        Line2D(
            [0], [0],
            marker="o",
            color="none",
            markerfacecolor=START_COLOR,
            markeredgecolor=START_COLOR,
            markersize=9,
            label="Start"
        ),

        Line2D(
            [0], [0],
            marker="o",
            color="none",
            markerfacecolor=GOAL_COLOR,
            markeredgecolor=GOAL_COLOR,
            markersize=9,
            label="Goal"
        ),

        Line2D(
            [0], [0],
            color=OPTIMAL_COLOR,
            linewidth=3,
            label="Optimal path"
        ),

        Line2D(
            [0], [0],
            color=NONOPTIMAL_COLOR,
            linewidth=3,
            label="Non-optimal path"
        )
    ]

    fig.legend(
        handles=legend_elements,
        loc="lower center",
        ncol=4,
        fontsize=10,
        frameon=False,
        bbox_to_anchor=(0.5, 0.015)
    )

    plt.subplots_adjust(
        top=0.91,
        bottom=0.13,
        left=0.08,
        right=0.96,
        hspace=0.85
    )

    # 自动保存高清图片
    plt.savefig(
        "weighted_astar_comparison.png",
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.show()


# ==========================================
# 4. 主实验程序
# ==========================================

def main():

    gmap = GridMap(TRAP_MAP)

    print("=" * 65)
    print("Weighted A* Non-optimal Path Experiment")
    print("=" * 65)

    print(
        "Normal terrain cost:",
        gmap.move_cost((0, 0))
    )

    print(
        "Swamp terrain cost:",
        gmap.move_cost((1, 1))
    )

    # Dijkstra 最优代价作为基准
    optimal = DijkstraPlanner().plan(
        gmap,
        START,
        GOAL
    )

    if not optimal.found:
        print("Error: Goal is unreachable.")
        return

    optimal_cost = optimal.cost

    results = {}

    # 运行三组实验
    for weight in WEIGHTS:

        planner = StudentAStarPlanner(
            weight=weight
        )

        result = planner.plan(
            gmap,
            START,
            GOAL
        )

        results[weight] = result

    # 输出实验结果
    print("\nExperiment Summary")
    print("-" * 65)

    print(
        f"{'Weight':<10}"
        f"{'Cost':<12}"
        f"{'Steps':<12}"
        f"{'Expanded':<12}"
        f"{'Result'}"
    )

    for weight, result in results.items():

        if not result.found:
            status = "No path"
        elif abs(result.cost - optimal_cost) < 1e-6:
            status = "Optimal"
        else:
            status = "Non-optimal"

        print(
            f"{weight:<10.1f}"
            f"{result.cost:<12.1f}"
            f"{result.steps:<12}"
            f"{result.expanded_count:<12}"
            f"{status}"
        )

    # 验证挑战任务
    r0 = results[0.0]
    r1 = results[1.0]
    r5 = results[5.0]

    if (
        r0.found
        and r1.found
        and r5.found
        and abs(r0.cost - optimal_cost) < 1e-6
        and abs(r1.cost - optimal_cost) < 1e-6
        and r5.cost > optimal_cost + 1e-6
    ):

        print("\n[PASS] Challenge completed!")

        increase = (
            (r5.cost - optimal_cost)
            / optimal_cost * 100
        )

        print(f"Cost increase: {increase:.2f}%")

    else:

        print(
            "\n[FAIL] Non-optimal path "
            "not reproduced."
        )

    # 绘制彩色路径规划图
    visualize_results(
        gmap,
        results,
        optimal_cost
    )


if __name__ == "__main__":
    main()
    