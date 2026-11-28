package pccontent

import (
	"os"
	"path/filepath"
	"testing"
)

func TestDefaultIsTheFirstChapterSummons(t *testing.T) {
	Recheck = 0
	t.Cleanup(func() { SetBanners(nil) })
	dir := t.TempDir()

	SetBanners(nil)
	if !BannerOpen("limited_59", false) {
		t.Fatal("with no choice in force every summon is open (Bunker's default)")
	}

	Use(dir) // no file yet
	if !BannerOpen(DefaultBanner, true) || BannerOpen("limited_59", false) || BannerOpen("chapter_2", true) {
		t.Fatal("a missing file opens the first chapter summons alone")
	}

	if err := Write(dir, Selection{Banners: []string{"limited_59"}}); err != nil {
		t.Fatal(err)
	}
	if !BannerOpen("limited_59", false) || BannerOpen("chapter_1", true) || BannerOpen("confirm_ssr", true) {
		t.Fatal("only the chosen summon is open, the permanent ones too can be closed")
	}

	// No summon chosen: one stays open all the same.
	if err := Write(dir, Selection{}); err != nil {
		t.Fatal(err)
	}
	if !BannerOpen(DefaultBanner, true) || BannerOpen("limited_59", false) {
		t.Fatal("an empty choice keeps the first chapter summons open")
	}

	// A broken file: the default.
	if err := os.WriteFile(filepath.Join(dir, FileName), []byte("{"), 0600); err != nil {
		t.Fatal(err)
	}
	if !BannerOpen(DefaultBanner, true) || BannerOpen("limited_59", false) {
		t.Fatal("a broken file falls back to the default")
	}
}

func TestOldFilesKeepThePermanentSummons(t *testing.T) {
	Recheck = 0
	t.Cleanup(func() { SetBanners(nil) })
	dir := t.TempDir()
	old := []byte("{\n  \"banners\": [\"limited_59\"],\n  \"events\": []\n}\n") // before version 2
	if err := os.WriteFile(filepath.Join(dir, FileName), old, 0600); err != nil {
		t.Fatal(err)
	}
	Use(dir)
	if !BannerOpen("limited_59", false) || !BannerOpen("chapter_3", true) || !BannerOpen("confirm_ssr", true) ||
		BannerOpen("limited_60", false) {
		t.Fatal("a file from before version 2 keeps the permanent summons open, as they were")
	}
}

func TestWriteKeepsEmptyLists(t *testing.T) {
	dir := t.TempDir()
	if err := Write(dir, Selection{}); err != nil {
		t.Fatal(err)
	}
	raw, err := os.ReadFile(filepath.Join(dir, FileName))
	if err != nil {
		t.Fatal(err)
	}
	want := "{\n  \"version\": 2,\n  \"banners\": [],\n  \"events\": []\n}\n"
	if string(raw) != want {
		t.Fatalf("file = %q", raw)
	}
	if Key("", 7) != "gacha_7" || Key("limited_59", 59) != "limited_59" {
		t.Fatal("Key")
	}
	if !AlwaysOpen(3, "chapter_1") || !AlwaysOpen(1, "confirm_ssr") || AlwaysOpen(1, "limited_59") {
		t.Fatal("AlwaysOpen")
	}
}
