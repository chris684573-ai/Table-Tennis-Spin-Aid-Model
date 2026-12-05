// Prototype receiver for Unity + OpenXR. Not a ready-made Magic Leap / XREAL project.
// Need a calibrated TableWorldAnchor transform! The default Unity origin is NOT physical world.
// Packet coordinates: x toward receiver, y rightward for receiver, z up (metres).
// Unity world mapping: (X,Y,Z) Unity = (world_y,world_z,world_x).
using System;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using UnityEngine;
using TMPro;

[Serializable]
public class SpinARPacket
{
    public int schema;
    public int frame_id;
    public float[] p;
    public float[] v;
    public float[] omega;
    public float rpm;
    public float confidence;
}

public class SpinARReceiver : MonoBehaviour
{
    public int listenPort = 5055;
    public Transform tableWorldAnchor;
    public Transform marker;
    public Transform spinAxis;
    public TextMeshPro label;
    [Range(0.0f, 0.5f)] public float displayPredictionSeconds = 0.03f;
    public float minimumConfidence = 0.6f;
    public float staleSeconds = 0.15f;

    private UdpClient listener;
    private Thread worker;
    private volatile bool running;
    private readonly object mutex = new object();
    private string queuedJson;
    private SpinARPacket lastPacket;
    private float receivedUnityTime;
    private int lastFrameId = -1;

    void Start()
    {
        if (tableWorldAnchor == null || marker == null) { Debug.LogError("Missing tableWorldAnchor or marker"); enabled=false; return; }
        listener = new UdpClient(listenPort);
        listener.Client.ReceiveTimeout = 200;
        running = true;
        worker = new Thread(ReceiveLoop) { IsBackground = true };
        worker.Start();
        marker.gameObject.SetActive(false);
    }

    void ReceiveLoop()
    {
        IPEndPoint sender = new IPEndPoint(IPAddress.Any, 0);
        while (running)
        {
            try
            {
                byte[] bytes = listener.Receive(ref sender);
                if(bytes.Length > 8192) continue;
                string json = Encoding.UTF8.GetString(bytes);
                lock(mutex) queuedJson = json;
            }
            catch (SocketException) { /* timeout, retry */ }
            catch (ObjectDisposedException) { break; }
        }
    }

    void Update()
    {
        string json = null;
        lock(mutex) { if (queuedJson != null) { json=queuedJson; queuedJson=null; } }
        if (json != null)
        {
            try
            {
                SpinARPacket p = JsonUtility.FromJson<SpinARPacket>(json);
                if (p != null && p.schema==1 && p.frame_id>lastFrameId &&
                    p.p!=null && p.p.Length==3 && p.v!=null && p.v.Length==3 &&
                    p.omega!=null && p.omega.Length==3)
                {
                    lastPacket=p;receivedUnityTime=Time.realtimeSinceStartup;
                    lastFrameId=p.frame_id;
                }
            }
            catch(Exception e) { Debug.LogWarning(e.Message); }
        }
        if(lastPacket==null || lastPacket.confidence<minimumConfidence ||
           Time.realtimeSinceStartup-receivedUnityTime>staleSeconds)
        {
            marker.gameObject.SetActive(false);return;
        }
        float age=Mathf.Clamp(Time.realtimeSinceStartup-receivedUnityTime,0,staleSeconds);
        float dt=displayPredictionSeconds+age;
        Vector3 targetLocal = new Vector3(
            lastPacket.p[1]+lastPacket.v[1]*dt,
            lastPacket.p[2]+lastPacket.v[2]*dt - 4.905f*dt*dt,
            lastPacket.p[0]+lastPacket.v[0]*dt);
        marker.gameObject.SetActive(true);
        // IMPORTANT: marker should be a child of aligned TableWorldAnchor.
        marker.position = tableWorldAnchor.TransformPoint(targetLocal);
        Vector3 axisLocal = new Vector3(lastPacket.omega[1],lastPacket.omega[2],lastPacket.omega[0]);
        if(spinAxis != null)
        {
            spinAxis.gameObject.SetActive(axisLocal.sqrMagnitude>10f);
            if(axisLocal.sqrMagnitude>10f)
                spinAxis.rotation=tableWorldAnchor.rotation * Quaternion.FromToRotation(Vector3.up,axisLocal.normalized);
        }
        if(label!=null)label.text = $"{lastPacket.rpm:0} RPM";
    }

    void OnDestroy()
    {
        running=false;
        if(listener!=null)listener.Close();
        if(worker!=null && worker.IsAlive)worker.Join(500);
    }
}
