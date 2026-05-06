# AWS Redeploy

Use these commands on your already deployed AWS server.

## Keep Existing Data

Use this when you want to preserve:

- database
- logs
- reports

```bash
cd ~/AegisMTD
chmod +x redeploy_keep_data.sh
./redeploy_keep_data.sh
```

## Clean Redeploy

Use this when you want a fresh platform state:

- clears stored attacks
- clears logs
- clears reports

```bash
cd ~/AegisMTD
chmod +x redeploy_clean.sh
./redeploy_clean.sh
```

## If You Use Git

Before redeploy:

```bash
cd ~/AegisMTD
git pull
```

Then run one of the scripts above.

## After Redeploy

Open:

- `http://YOUR_PUBLIC_IP`
- or your domain name

Check:

```bash
docker ps
docker-compose logs -f backend
```

## Notes

- `Real Defense Mode` should be used for live AWS attack testing.
- `Demo Mode` will still create simulated attack activity by design.
- Local loopback traffic on the server should not count as a real attacker.
