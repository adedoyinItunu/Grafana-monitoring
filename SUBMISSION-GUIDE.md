# Week 9 Submission Guide — Monitoring (Windows)

**What you're submitting:** A GitHub repo with the monitoring stack code + screenshots showing both Grafana panels working (CPU rate from class + memory usage from the assignment).

**Time needed:** 2–3 hours total. About 1 hour for EC2 setup + stack deploy, 1 hour for Grafana panel building + screenshots, 30 min for cleanup.

**Cost warning:** 1 t2.medium EC2 instance. Tear it down once submitted.

---

## The assignment in one sentence

Build the monitoring stack from class, add **two panels** to a Grafana dashboard:

1. **Panel 1 (from class):** CPU usage rate — `rate(node_cpu_seconds_total{mode="user"}[1m])`
2. **Panel 2 (the assignment):** Memory usage in Megabytes — `(node_memory_MemTotal_bytes - node_memory_MemFree_bytes) / 1024 / 1024`, with **unit set to Megabytes**.

Save the dashboard as "Pay-API Monitoring" and screenshot both panels.

---

## Phase 1 — Launch the EC2 instance

### Step 1.1 — Launch

EC2 → Launch instance:
- Name: `monitoring-stack`
- AMI: **Ubuntu Server 22.04 LTS**
- Instance type: **t2.medium** (2 GiB RAM is the minimum for 7 containers; t2.micro will OOM)
- Key pair: your bootcamp key
- Security group: create a new one called `monitoring-sg` with these inbound rules:
  - SSH (22) from "My IP"
  - Custom TCP **3000** from "My IP" (Grafana)
  - Custom TCP **5000** from "My IP" (pay-api — for testing)
  - Custom TCP **9090** from "My IP" (Prometheus — for testing)
  - Custom TCP **9100** from "My IP" (node-exporter — for testing)
- Storage: 20 GiB
- Launch

Wait for "Status check: 2/2 checks passed".

Note the **Public IPv4 address**.

### Step 1.2 — Install Docker on the instance

SSH in:

```powershell
ssh -i $HOME\.ssh\bootcamp-key.pem ubuntu@<monitoring-public-ip>
```

Run:

```bash
sudo apt-get update -y
sudo apt-get install -y ca-certificates curl gnupg

# Docker official install
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt-get update -y
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add ubuntu to docker group so we don't need sudo
sudo usermod -aG docker ubuntu

# Log out and back in so the group takes effect
exit
```

SSH back in:

```powershell
ssh -i $HOME\.ssh\bootcamp-key.pem ubuntu@<monitoring-public-ip>
```

Verify:

```bash
docker ps     # should work without sudo, return empty list
docker compose version
```

---

## Phase 2 — Get the stack onto the EC2

### Step 2.1 — Download my files to your laptop

Download the entire `monitoring-stack/` folder I shared. End up with:

```
C:\Users\YourName\Downloads\monitoring-stack\
├── docker-compose.yml
├── README.md
├── SUBMISSION-GUIDE.md
├── .gitignore
├── config\
│   ├── prometheus.yml
│   ├── loki-config.yml
│   └── alloy-config.alloy
├── pay-api\
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
└── traffic-generator\
    └── generate-traffic.sh
```

### Step 2.2 — Upload to the EC2

In a fresh PowerShell on your laptop:

```powershell
cd $HOME\Downloads
scp -i $HOME\.ssh\bootcamp-key.pem -r monitoring-stack ubuntu@<monitoring-public-ip>:~/
```

### Step 2.3 — Make the traffic generator executable

Back in your SSH session:

```bash
cd ~/monitoring-stack
chmod +x traffic-generator/generate-traffic.sh
```

---

## Phase 3 — Bring the stack up

### Step 3.1 — Build and start

```bash
cd ~/monitoring-stack
docker compose up -d --build
```

First time takes 2–3 minutes (downloads 6 images + builds the pay-api).

### Step 3.2 — Verify all 7 containers are up

```bash
docker compose ps
```

Should show all 7 as "Up" and "running":

- `pay-api`
- `traffic-generator`
- `node-exporter`
- `prometheus`
- `grafana`
- `loki`
- `alloy`

If any are "Exited" or "Restarting", check logs:

```bash
docker compose logs <service-name>
```

### Step 3.3 — Quick sanity checks

From the EC2 (or your laptop browser, since we opened the ports):

```bash
# Pay-api responding
curl http://localhost:5000

# Pay-api metrics endpoint exposing Prometheus format
curl http://localhost:5000/metrics | head -20

# Node-exporter metrics
curl http://localhost:9100/metrics | grep node_memory_MemTotal_bytes
```

Last command should show a line like `node_memory_MemTotal_bytes 4.123456789e+09` — proving the metric the assignment uses is actually being collected.

### Step 3.4 — Open Prometheus and verify scrape targets

In your laptop browser:

```
http://<monitoring-public-ip>:9090
```

Click **Status → Targets** in the top menu.

You should see 3 targets, all UP:
- `prometheus` (1/1 up)
- `pay-api-system` (1/1 up)
- `pay-api-app` (1/1 up)

If any are DOWN, click them to see the error. Most common cause: typo in `prometheus.yml`, but it shouldn't happen with my version.

---

## Phase 4 — Configure Grafana

### Step 4.1 — Login

Browser:

```
http://<monitoring-public-ip>:3000
```

Login:
- Username: `admin`
- Password: `admin`

It'll ask you to change the password on first login. Pick something simple but memorable.

### Step 4.2 — Add the Prometheus data source

Left sidebar → **Connections** → **Data sources** → **Add data source**

Find **Prometheus** in the list, click it.

- Name: `Prometheus` (default)
- Connection → URL: `http://prometheus:9090`
   (NOTE: not localhost — Grafana is in a Docker container, "prometheus" is the service name on the same Docker network)
- Scroll to the bottom → **Save & test**

You should see a green "Successfully queried the Prometheus API" banner.

### Step 4.3 — Add the Loki data source (optional but used in the class)

Same flow:
- Connections → Data sources → Add data source → **Loki**
- URL: `http://loki:3100`
- Save & test → green banner

---

## Phase 5 — Build the two panels (THE ASSIGNMENT)

This is the part that's actually graded. Do this carefully and screenshot each step.

### Step 5.1 — Create a new dashboard

Left sidebar → **Dashboards** → **New** (top right) → **New dashboard**

You're now on a blank dashboard. Click **+ Add visualization**.

Pick the data source: **Prometheus**.

You're now in the panel editor.

### Step 5.2 — Build Panel 1: CPU Usage Rate (from class)

Bottom of the panel editor, find the **Query** tab (default).

In the **Code** mode (toggle from Builder if needed), enter:

```
rate(node_cpu_seconds_total{mode="user"}[1m])
```

Click **Run queries** (top right of the query area). You should see a line graph appear in the panel preview at the top.

**Right sidebar — panel options:**
- Panel options → **Title:** `CPU Usage Rate (User Mode)`
- Panel options → **Description:** `User-mode CPU time per second per core`
- Visualization (icon at top of right sidebar): **Time series** (default — should already be selected)
- Standard options → **Unit:** type "percent" in the search → pick **Percent (0.0-1.0)**

Click **Apply** (top right of the editor) to save the panel.

You're back on the dashboard. The CPU panel is there.

### Step 5.3 — Build Panel 2: Memory Usage (THE ASSIGNMENT)

Click **Add → Visualization** (top right of the dashboard).

Data source: **Prometheus**.

In the **Code** mode of the query box, enter the EXACT query from the brief:

```
(node_memory_MemTotal_bytes - node_memory_MemFree_bytes) / 1024 / 1024
```

Click **Run queries**. You should see a line showing memory used in MB (it'll be a relatively flat line — memory usage doesn't change much).

**Right sidebar — panel options (CRITICAL):**
- Panel options → **Title:** `Memory Usage`
- Panel options → **Description:** `Total memory minus free memory, in megabytes`
- Visualization: **Time series**
- Standard options → **Unit:** type "megabytes" in the search → pick **Megabytes** (under Data → bytes section)

⚠️ **The unit is the part the brief specifically asks for.** Make sure you actually pick Megabytes from the unit dropdown, not just leave it as the default "short". The graph's Y axis should now show "MB" or values like "1.2 GiB" → "823 MB" depending on your instance.

Click **Apply**.

### Step 5.4 — Save the dashboard

Top right of the dashboard, click the **Save** icon (looks like a floppy disk — `Ctrl+S` works too).

- Name: **Pay-API Monitoring**
- Folder: General (default is fine)
- Click **Save**

### Step 5.5 — Take screenshots

You need to prove both panels work. Take these screenshots:

1. **Both panels visible on the dashboard** — make sure both have data showing as line graphs. Capture the dashboard title "Pay-API Monitoring" in the screenshot too.

2. **Memory panel close-up** showing:
   - The title "Memory Usage"
   - The Y-axis labeled in MB units
   - The query `(node_memory_MemTotal_bytes - node_memory_MemFree_bytes) / 1024 / 1024` visible (open the panel for editing if needed, take screenshot, then close)

3. **(Optional but nice)** the Prometheus targets page showing all 3 scrape jobs UP

Save them as:
- `screenshot-1-dashboard.png`
- `screenshot-2-memory-panel.png`
- `screenshot-3-targets.png`

`Windows + Shift + S` opens the Snipping Tool.

---

## Phase 6 — Submit

### Step 6.1 — Pull the project back to your laptop

You probably haven't changed anything on the EC2's copy (the dashboard lives in Grafana's database, not in files), but pull anyway in case you tweaked configs:

```powershell
cd $HOME\Downloads
scp -i $HOME\.ssh\bootcamp-key.pem -r ubuntu@<monitoring-public-ip>:~/monitoring-stack .\week9-final
```

### Step 6.2 — Push to GitHub

Create a new repo on GitHub: `week9-monitoring-stack` (Public, no README/.gitignore).

```powershell
cd $HOME\Downloads\week9-final
git init
git add .
git commit -m "Week 9 — Pay-API monitoring stack with custom Grafana dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/week9-monitoring-stack.git
git push -u origin main
```

### Step 6.3 — Submit

Per your earlier message, the submission mode for Week 9 wasn't clear. **Check your Slack** — usually it's the same channel as the class lesson notes.

Submit:
- **GitHub repo URL** (e.g. `https://github.com/globalitunu/week9-monitoring-stack`)
- **Screenshots** of:
  - The dashboard with both panels
  - The memory panel close-up (showing the query AND the Megabytes unit)
- A short note: "Week 9 monitoring assignment — added memory usage panel with the required PromQL query and Megabytes unit, dashboard saved as 'Pay-API Monitoring'."

---

## Phase 7 — Tear down

```bash
cd ~/monitoring-stack
docker compose down -v        # stops everything, removes volumes too
```

Then in AWS Console:
- EC2 → terminate `monitoring-stack` instance
- EC2 → Security Groups → delete `monitoring-sg`

---

## Common things that go wrong

**`docker compose up -d --build` fails with "no space left on device"**
→ Default 8 GiB EBS too small. You picked 20 GiB per Step 1.1, so this shouldn't happen — but if it does, expand the volume in EC2 → Volumes.

**`pay-api` container restarts in a loop**
→ `docker compose logs pay-api` to see why. Most common: Python syntax issue. The version I gave you is tested.

**Prometheus targets page shows `pay-api-app` as DOWN with "no such host"**
→ Containers can't see each other. Make sure they're on the same Docker network — Compose creates a default network automatically; this only fails if you've manually messed with the compose file. Try `docker compose down && docker compose up -d --build`.

**Grafana can't query Prometheus — "HTTP error 502 Bad Gateway"**
→ You used `localhost:9090` as the URL. From inside the Grafana container, "localhost" means Grafana itself. Use `http://prometheus:9090` (the service name).

**Memory panel shows huge numbers like 8.589934592e+09 instead of MB**
→ You forgot to set the unit. Edit the panel → right sidebar → Standard options → Unit → pick Megabytes.

**`node_memory_MemTotal_bytes` returns no data**
→ node-exporter isn't running, or Prometheus isn't scraping it. Check `docker compose ps` — node-exporter should be Up. Check Prometheus targets page — `pay-api-system` should be UP.

**Loki integration breaks the panel**
→ The assignment doesn't need Loki — it's there for completeness. If Loki is causing issues, you can comment out the loki and alloy services in `docker-compose.yml`. The dashboard panels work fine without Loki.

If anything else breaks, paste the exact error and I'll help.
