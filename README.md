# Sahih al-Buxoriy Reels loyihasi

## Hozirgi holat
- Kundalik avtomatik jadval **o'chirilgan**. Video faqat qo'lda ishga tushiriladi.
- Instagram'ga joylash **qulflangan** (`PUBLISH_ENABLED` o'zgaruvchisi yo'q).
- Haqiqiy ovoz, matn solishtirish va joylash hali sinalmagan.

## Qanday ishlaydi
1. `data/hadiths/001.json` dan hadis olinadi.
2. Tekshiruv: arabcha matn ochiq to'plam bilan solishtiriladi, inson tasdig'i va qiroat talab qilinadi.
3. ElevenLabs o'zbekcha ovoz yaratadi, tekshirilgan arabcha qiroat qo'shiladi.
4. Video yig'iladi va GitHub "Releases" bo'limida sizga ko'rsatiladi.
5. Instagram'ga faqat siz alohida tasdiqlasangiz chiqadi.

## Fayllar
| Fayl | Vazifasi |
|---|---|
| `data/hadiths/001.json` | Hadis matni, tarjima, roviy |
| `data/audio_manifest.json` | Qiroat: fayl, qori, manba, ruxsat, tekshiruvchi |
| `audio/arabic/` | Qiroat audiolari |
| `config.json` | Model, nutq tezligi (0.93) |
| `state.json` | Navbatdagi hadis raqami |
| `src/` | Tekshiruv, ovoz, video, joylash kodi |
| `.github/workflows/` | GitHub'dagi ishga tushirish tugmalari |

## O'rnatish (iPhone, Safari)
Bosqichlarni bittadan bajaring.

### 1. Repozitoriy yaratish
github.com ga kiring > o'ng yuqoridagi **+** > **New repository**.
Nom: `buxoriy-bot`. **Public** ni tanlang. **Add a README file** ni belgilang. **Create repository**.

### 2. Fayllarni joylash
Eng oson yo'l: GitHub'ni Claude'ga ulab, fayllarni yuklashni undan so'rang.
Qo'lda: **Add file > Create new file**, nom maydoniga to'liq yo'lni yozing
(masalan `src/build.py`), matnni nusxalab qo'ying, **Commit changes**.
iPhone'da papkani bir yo'la yuklash qulay emas, `.github` papkasi tushib qolishi mumkin.

### 3. Kalitlar
Repozitoriy > **Settings > Secrets and variables > Actions**.
- **Secrets > New repository secret**: `KALIT` (ElevenLabs API kaliti)
- **Variables > New repository variable**: `ELEVENLABS_VOICE_ID`

Qoidalar:
- Kalitni chatga, faylga, skrinshotga yoki commit xabariga yozmang.
- ElevenLabs'da faqat kerakli ruxsat (Text to Speech) va sarf limiti bilan kalit yarating.
- Kalit oshkor bo'lsa, darhol o'chirib, yangisini yarating.
Secrets ochiq repozitoriyda ham boshqalarga ko'rinmaydi.

### 4. Qiroat va tasdiq
- Ishonchli qorining, foydalanishga ruxsati bor 1-hadis yozuvini `audio/arabic/001.mp3` ga qo'ying.
- `data/audio_manifest.json` ni `audio_manifest.example.json` namunasi bo'yicha to'ldiring.
  `sha256` = fayl nazorat kodi, `cuts` = uch qism orasidagi ikki vaqt (soniya).
  Claude bu ikkisini hisoblab bera oladi.
- Matn va tarjimani ilmli kishi tekshirgach, `001.json` da `"approved": true` va `"reviewer": "ismi"`.

### 5. Sinov video
**Actions > Video tayyorlash > Run workflow**. Tugagach **Releases** bo'limida videoni ko'ring.
Ochiq repozitoriyda bu videoni boshqalar ham ko'ra oladi. Instagram'ga chiqmaydi.

## Keyinroq (hammasi sinovdan o'tgach)
1. Meta for Developers ilovasi, `instagram_business_content_publish` ruxsatli token.
2. Secret `IG_ACCESS_TOKEN` (taxminan 60 kunda yangilanadi), Variable `IG_USER_ID`.
3. **Settings > Environments > instagram** > Required reviewers: o'zingiz.
4. Variable `PUBLISH_ENABLED` = `true`.
5. Kundalik jadval uchun `build.yml` dagi `on:` ichiga qo'shing:
   `schedule: [{cron: "0 6 * * *"}]` (06:00 UTC).

Joylash: **Actions > Instagramga joylash** > hadis raqami va Release'dagi kod.
Uzilib qolsa, qayta urinmasdan avval Instagram'ni tekshiring.

## Videoni rad etish
Release'ni o'chiring va `state.json` da `"pending": null` qiling.
