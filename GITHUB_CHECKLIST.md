# GitHub Publishing Checklist

## ✅ Pre-Push Checklist

### 1. Personal Information ✅ DONE
- [x] No personal paths or usernames in code
- [x] No API keys or credentials
- [x] No email addresses (replace [YOUR CONTACT] placeholders)

### 2. Large Files ✅ DONE
- [x] `.gitignore` created
- [x] Large OneStop-Eye-Movements directory (5.1 GB) will be excluded
- [x] Only essential data files included (~7 MB total)

### 3. Licensing ✅ DONE
- [x] `LICENSE` file created (dual license: CC BY-SA 4.0 + MIT)
- [x] Attribution requirements documented
- [x] Source corpus citations included

### 4. Documentation ✅ DONE
- [x] GitHub-friendly README created (`README_GITHUB.md`)
- [x] Publication-ready methods documented
- [x] Supplementary tables ready
- [x] Verification report included

### 5. Repository Structure ✅ CLEAN
- [x] Main deliverable clearly identified (`final_passages_and_questions.txt`)
- [x] Scripts well-organized and documented
- [x] Data files properly structured
- [x] No unnecessary temporary files

---

## 🔧 Before You Push

### Step 1: Replace README.md

The current `README.md` is the original project documentation. Replace it with the GitHub version:

```bash
mv README.md README_ORIGINAL.md
mv README_GITHUB.md README.md
```

### Step 2: Update Placeholder Information

Search and replace in these files:
- `README.md`
- `LICENSE`
- `PUBLICATION_METHODS.md`
- `FINAL_DELIVERABLES.md`

**Placeholders to replace:**

| Placeholder | Replace With |
|-------------|--------------|
| `[YOUR NAME]` | Your full name |
| `[YOUR CONTACT]` | Your email or contact method |
| `[YOUR_REPO_URL]` | Your GitHub repo URL (after creating) |
| `[REPOSITORY_URL]` | Your GitHub repo URL (after creating) |

**Quick find command:**
```bash
grep -r "\[YOUR" README.md LICENSE PUBLICATION_METHODS.md FINAL_DELIVERABLES.md
```

### Step 3: Initialize Git Repository

```bash
# Initialize repo (if not already)
git init

# Add all files (respects .gitignore)
git add .

# Check what will be committed
git status

# Verify large files are excluded
git ls-files | xargs du -sh
```

**Expected to be excluded:**
- `OneStop-Eye-Movements/` (5.1 GB)

**Expected total repo size:** ~7-8 MB

### Step 4: Create First Commit

```bash
git commit -m "Initial commit: Difficulty-matched reading passages

- 4 passages × 10 questions (difficulty-matched)
- Publication-ready methods documentation
- Complete statistical validation
- Reproducible analysis pipeline"
```

### Step 5: Create GitHub Repository

1. Go to https://github.com/new
2. **Name:** `difficulty-matched-reading-passages` (or your choice)
3. **Description:** "Publication-ready difficulty-matched reading passages with comprehension questions for experimental psychology research"
4. **Public/Private:** Your choice
5. **Do NOT initialize** with README, .gitignore, or license (we have them)

### Step 6: Push to GitHub

```bash
# Add remote (replace with your repo URL)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Push
git branch -M main
git push -u origin main
```

---

## ⚠️ Important Warnings

### 1. Size Warning
**Do NOT commit OneStop-Eye-Movements/**
- It's 5.1 GB (exceeds GitHub's recommended 1 GB limit)
- Already in `.gitignore`
- Users can download it separately using instructions in README

### 2. License Compliance
**You MUST keep CC BY-SA 4.0 for passages**
- This is a legal requirement (derivative work from CC BY-SA source)
- Attribution to Berzak et al. and Vajjala & Lučić is required
- Cannot be relicensed under more restrictive terms

### 3. Attribution
**In your publications, you MUST cite:**
- Berzak et al. (2020) - OneStopQA corpus
- Vajjala & Lučić (2018) - OneStopEnglish corpus
- (Optional but appreciated) Your GitHub repo

---

## 📋 Post-Push Checklist

After pushing to GitHub:

### Required
- [ ] Update `[YOUR_REPO_URL]` in README.md to actual URL
- [ ] Push the updated README
- [ ] Verify repository appears correctly on GitHub
- [ ] Check that LICENSE displays correctly
- [ ] Test that .gitignore worked (no OneStop-Eye-Movements/)

### Recommended
- [ ] Add topics/tags: `reading-comprehension`, `psycholinguistics`, `experimental-psychology`, `corpus-linguistics`
- [ ] Create a release (tag as v1.0)
- [ ] Add DOI via Zenodo (for citability)
- [ ] Update publication with repo URL when paper is submitted

### Optional
- [ ] Add GitHub Actions for testing scripts
- [ ] Create a CONTRIBUTING.md
- [ ] Add issue templates
- [ ] Set up GitHub Pages for documentation

---

## 🧪 Final Verification Commands

Before considering it "done", run these:

```bash
# Check repo size
du -sh .git

# Should be ~7-8 MB, NOT > 1 GB

# Check .gitignore is working
git status --ignored

# Should show OneStop-Eye-Movements/ as ignored

# Verify no large files tracked
git ls-files | xargs du -sh | sort -h | tail -10

# None should be > 50 MB

# Check for personal info
grep -r "dramsay" .
grep -r "/Users/" .

# Should return nothing or only expected files
```

---

## ✅ Ready Indicators

Your repo is ready to push when:

- ✅ `.gitignore` excludes large files
- ✅ `README.md` is GitHub-friendly
- ✅ `LICENSE` file present with proper attribution
- ✅ All `[PLACEHOLDER]` values replaced
- ✅ No personal information in tracked files
- ✅ Repository size < 100 MB
- ✅ All documentation complete

---

## 🆘 If You Accidentally Pushed Large Files

If you accidentally committed/pushed the 5.1 GB eye-tracking data:

```bash
# Remove from Git history (DANGER: rewrites history)
git filter-branch --force --index-filter \
  "git rm -rf --cached --ignore-unmatch OneStop-Eye-Movements" \
  --prune-empty --tag-name-filter cat -- --all

# Force push (if already pushed)
git push origin --force --all
```

**Better:** Just delete the repo and start over if this happens.

---

## 📊 Repository Statistics

**Current state:**
- Total files: ~30
- Main deliverable: 40 KB
- Scripts: ~120 KB total
- Data files: ~7 MB
- Documentation: ~100 KB
- **Total (excluding OneStop-Eye-Movements):** ~7-8 MB ✅

**After push:**
- GitHub will display properly
- Clone time: < 10 seconds
- No LFS required
- All files directly browsable

---

## 🎯 Success Criteria

After pushing, verify:

1. **README displays correctly** on GitHub home page
2. **LICENSE shows** in repo header
3. **Main file** (`final_passages_and_questions.txt`) is viewable
4. **Scripts are** syntax-highlighted
5. **No warning** about large files
6. **Clone works** on another machine: `git clone [url]`

---

## Need Help?

- **Git/GitHub issues:** https://docs.github.com/
- **License questions:** https://creativecommons.org/licenses/by-sa/4.0/
- **Repo specific:** [Create an issue after pushing]
