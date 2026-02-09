import subprocess
import struct
import re
from pathlib import Path

INPUT_DIR = "input_videos"
OUTPUT_DIR = "output_motionphotos"

FRAME_POSITION = 0.5
VIDEO_DURATION = 15

# XMP Template untuk HP Tecno (TikTok Compatible)
TECNO_XMP_TEMPLATE = '''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 5.1.0-jc003">
  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description rdf:about=""
        xmlns:GCamera="http://ns.google.com/photos/1.0/camera/"
        xmlns:TCamera="http://ns.transsion.com/photos/1.0/camera/"
        xmlns:Container="http://ns.google.com/photos/1.0/container/"
        xmlns:Item="http://ns.google.com/photos/1.0/container/item/"
      GCamera:MotionPhoto="1"
      GCamera:MotionPhotoVersion="1"
      GCamera:MotionPhotoPresentationTimestampUs="1500000"
      TCamera:LivePhoto="1">
      <Container:Directory>
        <rdf:Seq>
          <rdf:li rdf:parseType="Resource">
            <Container:Item
              Item:Mime="image/jpeg"
              Item:Semantic="Primary"
              Item:Length="0"
              Item:Padding="0"/>
          </rdf:li>
          <rdf:li rdf:parseType="Resource">
            <Container:Item
              Item:Mime="video/mp4"
              Item:Semantic="MotionPhoto"
              Item:Length="{video_length}"
              Item:Padding="0"/>
          </rdf:li>
        </rdf:Seq>
      </Container:Directory>
    </rdf:Description>
  </rdf:RDF>
</x:xmpmeta>'''


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def get_video_duration_seconds(video_path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(video_path),
    ]
    return float(subprocess.check_output(cmd).decode().strip())


def extract_frame(video_path: Path, jpg_out: Path):
    duration = get_video_duration_seconds(video_path)
    ts = max(0.0, duration * FRAME_POSITION)
    cmd = [
        "ffmpeg", "-y", "-ss", str(ts),
        "-i", str(video_path),
        "-frames:v", "1", "-q:v", "2",
        str(jpg_out),
    ]
    run(cmd)


def convert_to_mp4(video_path: Path, mp4_out: Path):
    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-c:v", "libx264", "-crf", "18", "-preset", "slow",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "256k",
        "-t", str(VIDEO_DURATION),
        str(mp4_out),
    ]
    run(cmd)


def create_xmp_metadata(video_length: int) -> bytes:
    """Buat XMP metadata dengan format Tecno."""
    xmp = TECNO_XMP_TEMPLATE.format(video_length=video_length)
    return xmp.encode('utf-8')


def create_motion_photo(jpg_path: Path, mp4_path: Path, output_path: Path):
    """Buat Motion Photo yang kompatibel dengan Gallery dan TikTok (Tecno)."""
    with open(jpg_path, 'rb') as f:
        jpg_data = f.read()
    with open(mp4_path, 'rb') as f:
        mp4_data = f.read()
    
    # Buat XMP dengan video length
    xmp_data = create_xmp_metadata(len(mp4_data))
    
    if jpg_data[:2] != b'\xff\xd8':
        raise ValueError("Invalid JPEG")
    
    result = bytearray()
    result.extend(b'\xff\xd8')
    
    # Tambahkan XMP segment
    xmp_header = b'http://ns.adobe.com/xap/1.0/\x00'
    xmp_segment = xmp_header + xmp_data
    segment_length = len(xmp_segment) + 2
    app1_xmp = b'\xff\xe1' + struct.pack('>H', segment_length) + xmp_segment
    result.extend(app1_xmp)
    
    # Tambahkan sisa JPEG dari input
    pos = 2
    while pos < len(jpg_data) - 4:
        marker = jpg_data[pos:pos+2]
        if marker == b'\xff\xe1':  # Skip existing APP1
            length = struct.unpack('>H', jpg_data[pos+2:pos+4])[0]
            pos += 2 + length
        elif marker[0] == 0xff and marker[1] in range(0xe0, 0xf0):
            length = struct.unpack('>H', jpg_data[pos+2:pos+4])[0]
            result.extend(jpg_data[pos:pos+2+length])
            pos += 2 + length
        else:
            break
    
    result.extend(jpg_data[pos:])
    result.extend(mp4_data)
    
    with open(output_path, 'wb') as f:
        f.write(result)


def process_video(video_path: Path, output_name: str, out_dir: Path):
    jpg_temp = out_dir / f"{output_name}_temp.jpg"
    mp4_temp = out_dir / f"{output_name}_temp.mp4"
    output_path = out_dir / f"MVIMG_{output_name}.jpg"

    print(f"\n[+] Processing: {video_path.name}")
    print(f"    Output name: MVIMG_{output_name}.jpg")

    print("    -> Extracting frame...")
    extract_frame(video_path, jpg_temp)

    print("    -> Converting video...")
    convert_to_mp4(video_path, mp4_temp)

    print("    -> Creating Motion Photo...")
    create_motion_photo(jpg_temp, mp4_temp, output_path)

    jpg_temp.unlink()
    mp4_temp.unlink()

    print(f"    -> OK: {output_path.name}")
    return output_path


def list_videos(in_dir: Path) -> list:
    videos = set()
    for ext in ["*.mp4", "*.mov", "*.avi", "*.mkv"]:
        videos.update(in_dir.glob(ext))
        videos.update(in_dir.glob(ext.upper()))
    return sorted(videos, key=lambda x: x.name.lower())


def interactive_menu():
    print("=" * 60)
    print("         MOTION PHOTO CREATOR FOR TECNO")
    print("           Compatible with TikTok")
    print("                 by Athiief")
    print("=" * 60)
    
    in_dir = Path(INPUT_DIR)
    out_dir = Path(OUTPUT_DIR)
    
    out_dir.mkdir(parents=True, exist_ok=True)
    in_dir.mkdir(parents=True, exist_ok=True)
    
    while True:
        videos = list_videos(in_dir)
        
        print(f"\n📁 Folder input: {in_dir.resolve()}")
        print(f"📁 Folder output: {out_dir.resolve()}")
        print(f"⏱️  Durasi video: {VIDEO_DURATION} detik")
        print()
        
        if not videos:
            print("[!] Tidak ada video di folder input.")
            print("    Taruh file video (.mp4, .mov, .avi, .mkv) ke folder 'input_videos'")
            input("\nTekan Enter untuk refresh...")
            continue
        
        print("📹 Video tersedia:")
        print("-" * 40)
        for i, v in enumerate(videos, 1):
            size_mb = v.stat().st_size / (1024 * 1024)
            print(f"  [{i}] {v.name} ({size_mb:.1f} MB)")
        
        print("-" * 40)
        print("  [A] Proses semua video")
        print("  [Q] Keluar")
        print()
        
        choice = input("Pilih nomor video atau opsi: ").strip().upper()
        
        if choice == 'Q':
            print("\n👋 Sampai jumpa!")
            break
        
        if choice == 'A':
            print(f"\n[*] Memproses {len(videos)} video...")
            results = []
            for v in videos:
                try:
                    output = process_video(v, v.stem, out_dir)
                    results.append(output)
                except Exception as e:
                    print(f"[X] Failed: {v.name} - {e}")
            
            print("\n" + "=" * 60)
            print(f"[✓] Selesai! {len(results)} file berhasil dibuat.")
            input("\nTekan Enter untuk lanjut...")
            continue
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(videos):
                selected = videos[idx]
                print(f"\nVideo terpilih: {selected.name}")
                
                default_name = selected.stem
                output_name = input(f"Nama output [{default_name}]: ").strip()
                if not output_name:
                    output_name = default_name
                
                output_name = re.sub(r'[<>:"/\\|?*]', '_', output_name)
                
                try:
                    result = process_video(selected, output_name, out_dir)
                    print("\n" + "=" * 60)
                    print(f"[✓] Berhasil! File: {result}")
                except Exception as e:
                    print(f"\n[X] Gagal: {e}")
                
                input("\nTekan Enter untuk lanjut...")
            else:
                print("[!] Nomor tidak valid.")
        except ValueError:
            print("[!] Pilihan tidak valid.")


def main():
    interactive_menu()


if __name__ == "__main__":
    main()
