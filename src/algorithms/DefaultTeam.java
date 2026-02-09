package algorithms;
import java.awt.Point;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.Set;
import java.util.HashMap;
import java.util.Map;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.PrintStream;
import java.io.BufferedReader;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.Comparator;

public class DefaultTeam {

    public ArrayList<Point> calculDominatingSet(ArrayList<Point> points, int edgeThreshold) {
        if (points == null || points.isEmpty()) {
            return new ArrayList<Point>();
        }

        // Graphe des voisins avec k = 3 par défaut
        Map<Point, Set<Point>> neighbors = buildNeighborGraph(points, edgeThreshold);

        Set<Point> covered = new HashSet<>();
        Set<Point> dominatingSet = new HashSet<>();

        ArrayList<Point> sortedPoints = new ArrayList<>(points);
        sortedPoints.sort(Comparator.comparingInt((Point p) -> neighbors.get(p).size()).reversed());

        while (covered.size() < points.size()) {
            Point bestPoint = null;
            int bestGain = 0;

            for (Point candidate : sortedPoints) {
                if (dominatingSet.contains(candidate)) continue;

                int gain = 0;
                if (!covered.contains(candidate)) gain++;

                for (Point n : neighbors.get(candidate)) {
                    if (!covered.contains(n)) gain++;
                }

                if (gain > bestGain) {
                    bestGain = gain;
                    bestPoint = candidate;
                }
            }

            if (bestPoint == null) break;

            dominatingSet.add(bestPoint);
            covered.add(bestPoint);
            covered.addAll(neighbors.get(bestPoint));
        }

        ArrayList<Point> result = new ArrayList<>(dominatingSet);

        result = optimize(result, points, neighbors);
        result = optimize(result, points, neighbors);

        return result;
    }

    private ArrayList<Point> optimize(ArrayList<Point> set, ArrayList<Point> points, Map<Point, Set<Point>> neighbors) {
        boolean improved = true;

        while (improved) {
            improved = false;
            for (int i = 0; i < set.size(); i++) {
                Point removed = set.get(i);

                Set<Point> stillCovered = new HashSet<>();
                for (Point p : set) {
                    if (!p.equals(removed)) {
                        stillCovered.add(p);
                        stillCovered.addAll(neighbors.get(p));
                    }
                }

                if (stillCovered.size() >= points.size()) {
                    set.remove(i);
                    improved = true;
                    break;
                }
            }
        }
        return set;
    }

    private Map<Point, Set<Point>> buildNeighborGraph(ArrayList<Point> points, int edgeThreshold) {
        Map<Point, Set<Point>> neighbors = new HashMap<>();
        double thresholdSquared = edgeThreshold * edgeThreshold;

        for (Point p : points) {
            neighbors.put(p, new HashSet<Point>());
        }

        for (int i = 0; i < points.size(); i++) {
            Point p1 = points.get(i);
            for (int j = i + 1; j < points.size(); j++) {
                Point p2 = points.get(j);

                double dx = p1.getX() - p2.getX();
                double dy = p1.getY() - p2.getY();
                double distSquared = dx * dx + dy * dy;

                if (distSquared <= thresholdSquared) {
                    neighbors.get(p1).add(p2);
                    neighbors.get(p2).add(p1);
                }
            }
        }
        return neighbors;
    }

    private void saveToFile(String filename, ArrayList<Point> result) {
        int index = 0;
        try {
            while (true) {
                BufferedReader input = new BufferedReader(
                    new InputStreamReader(new FileInputStream(filename + index + ".points"))
                );
                input.close();
                index++;
            }
        } catch (Exception e) {
            printToFile(filename + index + ".points", result);
        }
    }

    private void printToFile(String filename, ArrayList<Point> points) {
        try {
            PrintStream output = new PrintStream(new FileOutputStream(filename));
            for (Point p : points) {
                output.println((int)p.getX() + " " + (int)p.getY());
            }
            output.close();
        } catch (FileNotFoundException e) {
            System.err.println("I/O exception: unable to create " + filename);
        }
    }

    private ArrayList<Point> readFromFile(String filename) {
        ArrayList<Point> points = new ArrayList<>();
        try {
            BufferedReader input = new BufferedReader(
                new InputStreamReader(new FileInputStream(filename))
            );

            String line;
            while ((line = input.readLine()) != null) {
                String[] parts = line.split("\\s+");
                points.add(new Point(Integer.parseInt(parts[0]), Integer.parseInt(parts[1])));
            }
            input.close();
        } catch (Exception e) {
            System.err.println("Could not read file: " + filename);
        }
        return points;
    }
}
