package algorithms;

import robotsimulator.Brain;
import characteristics.Parameters;
import characteristics.IFrontSensorResult;
import characteristics.IRadarResult;

import java.util.ArrayList;

public class Stage7MainA extends Brain {

  private static final double ANGLEPRECISION = 0.01;
  private static final int TEAM = 0xBADDAD;
  private static final int FALLBACK = 0xFA11BAC;
  private static final int OVER = 0xC00010FF;

  private double enemyX, enemyY;
  private boolean fallbackOrder = false;

  public void activate() {
    fallbackOrder = false;
  }

  public void step() {
    ArrayList<String> messages = fetchAllMessages();
    for (String m : messages) process(m);

    if (fallbackOrder) {
      fallbackMovement();
      return;
    }

    // Sinon comportement normal (avance tout droit)
    move();
  }

  private void fallbackMovement() {
    double angleToEnemy = Math.atan2(enemyY - getY(), enemyX - getX());
    double oppositeAngle = normalize(angleToEnemy + Math.PI);

    // on tourne vers l’opposé et on recule
    if (!isSameDirection(getHeading(), oppositeAngle))
      stepTurn(Parameters.Direction.LEFT);
    else
      moveBackwards();
  }

  private boolean isSameDirection(double a, double b){
    return Math.abs(normalize(a)-normalize(b))<ANGLEPRECISION;
  }

  private double normalize(double a){
    while(a<0) a+=2*Math.PI;
    while(a>=2*Math.PI) a-=2*Math.PI;
    return a;
  }

  private void process(String m) {
    String[] t = m.split(":");
    if (Integer.parseInt(t[1]) == TEAM && Integer.parseInt(t[2]) == FALLBACK) {
      fallbackOrder = true;
      enemyX = Double.parseDouble(t[3]);
      enemyY = Double.parseDouble(t[4]);
    }
  }
}
