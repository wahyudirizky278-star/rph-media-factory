# RPH AI Media Factory

Monolit modular (FastAPI + Celery + PostgreSQL + Redis) dalam Docker Compose pada satu PC workstation.
Dokumen acuan: `docs/blueprint/RPH_AI_Media_Factory_Technical_Blueprint_Phase01_Revisi_Final.pdf`.

## Status: P1 - Repository & Environment

Yang ada di P1: struktur repo, Docker Compose (postgres 16, redis 7, api, worker-cpu), health check tiap service,
unit test awal, dan CI. **Belum ada** (sengaja): database/model/migrasi, auth, provider AI, pipeline, UI, ADB -> P2 dan seterusnya.
Tidak ada API berbayar yang dipanggil dan tidak ada data dummy yang meniru integrasi nyata.

Service P1 (nginx menyusul di P8, worker-io di P9):

| Service | Image | Port host (default) | Health check |
|---|---|---|---|
| postgres | `postgres:16-alpine` | 127.0.0.1:5432 | `pg_isready` |
| redis | `redis:7-alpine` | 127.0.0.1:6379 | `redis-cli ping` |
| api | build `Dockerfile.api` | 127.0.0.1:8000 | `GET /healthz` |
| worker-cpu | build `Dockerfile.worker` | - | `celery inspect ping` |

`/healthz` hanya *liveness* API. Pemeriksaan DB/Redis (`/api/v1/health`) adalah lingkup P2.

## Prasyarat (Windows 11)

1. **WSL2 + Ubuntu 24.04**: PowerShell (Admin) -> `wsl --install -d Ubuntu-24.04`, restart.
2. **Docker Desktop** (backend WSL2). Settings -> Resources -> WSL integration -> aktifkan untuk Ubuntu-24.04.
3. Di terminal Ubuntu: `sudo apt update && sudo apt install -y make git python3`.
4. Clone repo **di dalam filesystem WSL** (mis. `~/rph-media-factory`), bukan di `/mnt/c/...` (jauh lebih cepat dan menghindari masalah izin/CRLF).

> Tanpa WSL: bisa memakai Git Bash + `make` (mis. `winget install ezwinports.make`) dan Python 3 untuk `make init`.
> Atau tanpa make sama sekali, lihat "Tanpa make" di bawah.

## Instalasi dan menjalankan

```bash
git clone <url-repo-privat> rph-media-factory && cd rph-media-factory
make init      # membuat .env dengan password PostgreSQL acak + folder storage/
make up        # build image, nyalakan semua service, tunggu sampai healthy
make health    # tampilkan status + GET /healthz
```

Buka http://127.0.0.1:8000/docs (dokumentasi OpenAPI) dan http://127.0.0.1:8000/healthz.

Perintah lain: `make help` (daftar lengkap), `make logs`, `make ps`, `make down`, `make test`, `make lint`.
`make clean` menghapus volume data (minta konfirmasi).

### Tanpa make (PowerShell / terminal apa pun)

```powershell
Copy-Item .env.example .env
# Edit .env: isi POSTGRES_PASSWORD dengan password kuat milik Anda sendiri
docker compose up -d --build --wait --wait-timeout 180
docker compose ps
Invoke-WebRequest http://127.0.0.1:8000/healthz
```

## Menjalankan test

```bash
make test         # di container python:3.12, tanpa install apa pun di host
make test-local   # Python lokal: pip install -r backend/requirements-dev.txt dulu
```

Semua test default tidak memanggil layanan berbayar. Test API/Celery otomatis dilewati bila dependensinya belum terpasang
(di `make test` dan CI dependensi selalu terpasang, jadi tidak dilewati).

## Kriteria lulus P1 (blueprint bagian 11)

- [ ] `make up` menyalakan semua service dan keempatnya berstatus `healthy`
- [ ] `make health` menampilkan `GET /healthz -> 200`
- [ ] `make test` hijau (tidak ada test yang gagal; tidak ada skip untuk API/Celery)
- [ ] `make lint` bersih
- [ ] CI GitHub Actions hijau (job `unit` dan `stack`)

## Keamanan

- `.env` ada di `.gitignore`; hanya `.env.example` yang di-commit dan tidak berisi rahasia.
- Postgres dan Redis hanya di-bind ke `127.0.0.1`. API default `127.0.0.1`; ubah `API_BIND=0.0.0.0` hanya bila perlu akses LAN
  dan pastikan Windows Firewall tidak membuka port ke jaringan luar.
- Container API/worker berjalan sebagai user non-root (uid 10001).
- Jangan jalankan `docker compose down -v` kecuali memang ingin menghapus data.

## Troubleshooting

| Gejala | Penyebab / solusi |
|---|---|
| `POSTGRES_PASSWORD kosong` | Jalankan `make init` atau isi `POSTGRES_PASSWORD` di `.env`. |
| `port is already allocated` | Port bentrok (mis. Postgres lokal). Ubah `POSTGRES_PORT`/`REDIS_PORT`/`API_PORT` di `.env`. |
| `unknown flag: --wait-timeout` | Docker Compose terlalu lama; update Docker Desktop. |
| Password Postgres diubah tapi login gagal | Volume lama masih memakai password lama: `make clean` (hapus data) lalu `make up`. |
| Skrip error `\r` / `bad interpreter` | File berakhiran CRLF. Clone ulang di dalam WSL; `.gitattributes` memaksa LF. |
| Service `unhealthy` | `docker compose logs <service>`; worker butuh sampai ~30 detik pada start pertama. |

## Anggaran

P1 tidak menambah biaya: tidak ada panggilan API berbayar dan tidak ada pembelian. Batas total Phase 01 tetap Rp100.000.000
(blueprint bagian 17-18).
