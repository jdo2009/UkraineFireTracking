import time

import pandas
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from datetime import datetime
from sklearn.cluster import KMeans
from scipy.spatial import ConvexHull
import numpy as np

# NOTE THAT THE EXCEL FILE MUST BE CLOSED!!!
# Should be an xlsx file in the Modis Directory
xfile = pandas.read_excel(r'C:\Users\jackd\OneDrive\Desktop\modis_2024_Ukraine.xlsx', engine='openpyxl')



fires = []
sorted_fire = [[] for _ in range(53)]  # adjusted to include week 52

def highlight_clusters(ax, X, labels, colors=None, alpha=0.3):

    for i in range(len(set(labels))):
        cluster_points = X[labels == i]
        if len(cluster_points) >= 3:  # ConvexHull needs 3 points minimum
            verts = cluster_points[ConvexHull(cluster_points).vertices]
            if len(cluster_points) <= 15:
                ax.fill(verts[:, 1], verts[:, 0], color=colors[0], alpha=0.1)
            elif len(cluster_points) <= 150:
                ax.fill(verts[:, 1], verts[:, 0], color=colors[0], alpha=len(cluster_points)/150)
            else:
                ax.fill(verts[:, 1], verts[:, 0], color=colors[0], alpha=1)


def import_load_convert(file):
    print("import: complete")

    for index, row in file.iterrows():
        filtered_row = {k: v for k, v in row.items() if k in ["latitude", "longitude", "brightness", "acq_date"]}
        fires.append(filtered_row)

    print("loading: complete")

    for fire in fires:
        fire["longitude"] = float(fire["longitude"])
        fire["latitude"] = float(fire["latitude"])
        fire["acq_date"] = fire["acq_date"].isocalendar().week
        sorted_fire[fire["acq_date"]].append(fire)





    print("conversion: complete")
    #print(sorted_fire)



def animate_plot():
    fig, ax = plt.subplots()


    dummy_scatter = ax.scatter([0, 1], [0, 1], c=[310, 370], cmap='magma', alpha=1)
    plt.colorbar(dummy_scatter, ax=ax, label='Fire Intensity')

    def animate(i):
        ax.clear

        ax.set_xlim(22, 40)
        ax.set_ylim(40, 58)
        ax.set_aspect('equal', adjustable='box')

        # THIS MUST GO BEFORE EVERYTHING
        for coll in ax.collections:
            coll.remove()
        for patch in ax.patches:
            patch.remove()


        ax.scatter([fire["longitude"] for fire in fires], [fire["latitude"] for fire in fires], color='lightgrey', s=2,alpha=0.6)


        # Setting Points Up
        if i != 0:
            week_data = sorted_fire[i] + sorted_fire[i-1]
        else:
            week_data = sorted_fire[i]

        lats = [fire["latitude"] for fire in week_data]
        longs = [fire["longitude"] for fire in week_data]
        intensity = [fire["brightness"] for fire in week_data]


        # Clustering
        X = np.array(list(zip(lats, longs)))
        clusters = 25

        if len(X) < 3:
            None
        elif len(X) < clusters*3:
            kmeans = KMeans(n_clusters=len(X)//3, random_state=0, n_init=10).fit(X)
            highlight_clusters(ax, X, kmeans.labels_, ['lightcoral'])
        else:
            kmeans = KMeans(n_clusters=clusters, random_state=0, n_init=10).fit(X)
            highlight_clusters(ax, X, kmeans.labels_, ['lightcoral'])



        # Mapping Fires, Title, Ect.
        sc = ax.scatter(longs, lats, c=intensity, cmap='magma', s=1, alpha=0.5, vmin=310, vmax=370)
        ax.set_title(f"2024  Fire Ukraine – Week {i}")
        return sc,


    ani = animation.FuncAnimation(fig, animate, frames=len(sorted_fire), interval=500, repeat=False)
    return ani



import_load_convert(xfile)
anim = animate_plot()
plt.show()
