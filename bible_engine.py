# -*- coding: utf-8 -*-
"""
성경 XML 로더 및 구절 조회 유틸리티

지원 형식:
    <bible translation="...">
      <testament name="Old|New">
        <book number="1..66">
          <chapter number="1..">
            <verse number="1..">본문</verse>
"""
import os
import sys
import xml.etree.ElementTree as ET

BOOKS_KO = (
    "창세기", "출애굽기", "레위기", "민수기", "신명기",
    "여호수아", "사사기", "룻기", "사무엘상", "사무엘하",
    "열왕기상", "열왕기하", "역대상", "역대하", "에스라",
    "느헤미야", "에스더", "욥기", "시편", "잠언",
    "전도서", "아가", "이사야", "예레미야", "예레미야애가",
    "에스겔", "다니엘", "호세아", "요엘", "아모스",
    "오바댜", "요나", "미가", "나훔", "하박국",
    "스바냐", "학개", "스가랴", "말라기",
    "마태복음", "마가복음", "누가복음", "요한복음", "사도행전",
    "로마서", "고린도전서", "고린도후서", "갈라디아서", "에베소서",
    "빌립보서", "골로새서", "데살로니가전서", "데살로니가후서", "디모데전서",
    "디모데후서", "디도서", "빌레몬서", "히브리서", "야고보서",
    "베드로전서", "베드로후서", "요한일서", "요한이서", "요한삼서",
    "유다서", "요한계시록",
)

BOOKS_EN = (
    "Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy",
    "Joshua", "Judges", "Ruth", "1 Samuel", "2 Samuel",
    "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles", "Ezra",
    "Nehemiah", "Esther", "Job", "Psalms", "Proverbs",
    "Ecclesiastes", "Song of Songs", "Isaiah", "Jeremiah", "Lamentations",
    "Ezekiel", "Daniel", "Hosea", "Joel", "Amos",
    "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk",
    "Zephaniah", "Haggai", "Zechariah", "Malachi",
    "Matthew", "Mark", "Luke", "John", "Acts",
    "Romans", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians",
    "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians", "1 Timothy",
    "2 Timothy", "Titus", "Philemon", "Hebrews", "James",
    "1 Peter", "2 Peter", "1 John", "2 John", "3 John",
    "Jude", "Revelation",
)

BOOKS_CEB = (
    "Genesis", "Exodo", "Levitico", "Mga Numero", "Deuteronomio",
    "Josue", "Mga Maghuhukom", "Rut", "1 Samuel", "2 Samuel",
    "1 Mga Hari", "2 Mga Hari", "1 Cronicas", "2 Cronicas", "Esdras",
    "Nehemias", "Ester", "Job", "Mga Salmo", "Mga Panultihon",
    "Ecclesiastes", "Awit ni Solomon", "Isaias", "Jeremias", "Mga Pagbangotan",
    "Ezequiel", "Daniel", "Oseas", "Joel", "Amos",
    "Abdias", "Jonas", "Miqueas", "Nahum", "Habacuc",
    "Sofonias", "Hageo", "Zacarias", "Malaquias",
    "Mateo", "Marcos", "Lucas", "Juan", "Mga Buhat",
    "Mga Taga-Roma", "1 Mga Taga-Corinto", "2 Mga Taga-Corinto", "Mga Taga-Galacia", "Mga Taga-Efeso",
    "Mga Taga-Filipos", "Mga Taga-Colosas", "1 Mga Taga-Tesalonica", "2 Mga Taga-Tesalonica", "1 Timoteo",
    "2 Timoteo", "Tito", "Filemon", "Mga Hebreo", "Santiago",
    "1 Pedro", "2 Pedro", "1 Juan", "2 Juan", "3 Juan",
    "Judas", "Pinadayag",
)

BOOKS_KO_SHORT = (
    "창", "출", "레", "민", "신", "수", "삿", "룻", "삼상", "삼하",
    "왕상", "왕하", "대상", "대하", "스", "느", "에", "욥", "시", "잠",
    "전", "아", "사", "렘", "애", "겔", "단", "호", "욜", "암",
    "옵", "욘", "미", "나", "합", "습", "학", "슥", "말",
    "마", "막", "눅", "요", "행", "롬", "고전", "고후", "갈", "엡",
    "빌", "골", "살전", "살후", "딤전", "딤후", "딛", "몬", "히", "약",
    "벧전", "벧후", "요일", "요이", "요삼", "유", "계",
)

BOOKS_EN_SHORT = (
    "Gen", "Exo", "Lev", "Num", "Deu", "Jos", "Jdg", "Rut", "1Sa", "2Sa",
    "1Ki", "2Ki", "1Ch", "2Ch", "Ezr", "Neh", "Est", "Job", "Psa", "Pro",
    "Ecc", "Son", "Isa", "Jer", "Lam", "Eze", "Dan", "Hos", "Joe", "Amo",
    "Oba", "Jon", "Mic", "Nah", "Hab", "Zep", "Hag", "Zec", "Mal",
    "Mat", "Mar", "Luk", "Joh", "Act", "Rom", "1Co", "2Co", "Gal", "Eph",
    "Phi", "Col", "1Th", "2Th", "1Ti", "2Ti", "Tit", "Phm", "Heb", "Jam",
    "1Pe", "2Pe", "1Jn", "2Jn", "3Jn", "Jud", "Rev",
)

BOOKS_CEB_SHORT = (
    "Gen", "Exo", "Lev", "Num", "Deu", "Jos", "Mag", "Rut", "1Sa", "2Sa",
    "1Ha", "2Ha", "1Cr", "2Cr", "Esd", "Neh", "Est", "Job", "Sal", "Pan",
    "Ecc", "Awi", "Isa", "Jer", "Pag", "Eze", "Dan", "Ose", "Joe", "Amo",
    "Abd", "Jon", "Miq", "Nah", "Hab", "Sof", "Hag", "Zac", "Mal",
    "Mat", "Mar", "Luc", "Jua", "Buh", "Rom", "1Co", "2Co", "Gal", "Efe",
    "Fil", "Col", "1Te", "2Te", "1Ti", "2Ti", "Tit", "Flm", "Heb", "San",
    "1Pe", "2Pe", "1Ju", "2Ju", "3Ju", "Jud", "Pin",
)


def _detect_lang(display_name: str, translation_attr: str) -> str:
    combined = f"{display_name} {translation_attr}".lower()
    if "cebuano" in combined or "rcpv" in combined or "bisaya" in combined or "balita" in combined:
        return "ceb"
    if any("\uac00" <= ch <= "\ud7a3" for ch in display_name) or "korean" in combined or "nkrv" in combined:
        return "ko"
    return "en"


def book_name_for(book_num: int, lang: str = "ko") -> str:
    idx = int(book_num) - 1
    table = BOOKS_KO if lang == "ko" else (BOOKS_CEB if lang == "ceb" else BOOKS_EN)
    if 0 <= idx < len(table):
        return table[idx]
    return f"Book {book_num}"


def book_short_name_for(book_num: int, lang: str = "ko") -> str:
    """성경 66권의 단축 이름(창, 출, ... 계 / Gen, Exo, ... Rev)을 반환한다."""
    idx = int(book_num) - 1
    table = BOOKS_KO_SHORT if lang == "ko" else (BOOKS_CEB_SHORT if lang == "ceb" else BOOKS_EN_SHORT)
    if 0 <= idx < len(table):
        return table[idx]
    return str(book_num)


def user_bibles_dir(settings_dir: str = None) -> str:
    """사용자가 추가한 성경 XML 파일을 저장할 폴더.

    기본 역본(개역개정, NIV, RCPV 등)이 실제로 들어 있는 bibles 폴더에 함께 저장한다.
    (테스트 환경 BGPT_SETTINGS_DIR 에서는 임시 설정 폴더 아래를 사용하며,
    쓰기 권한이 없으면 settings_dir/bibles 로 대체한다.)
    """
    if settings_dir and os.environ.get("BGPT_SETTINGS_DIR"):
        folder = os.path.join(settings_dir, "bibles")
        os.makedirs(folder, exist_ok=True)
        return folder
    # 기본 역본 XML 파일이 실제로 위치한 폴더를 우선 찾는다 (exe 에서는 _internal/bibles)
    candidates = []
    for _name, fpath in discover_bible_files(settings_dir=settings_dir):
        d = os.path.dirname(os.path.abspath(fpath))
        if d not in candidates:
            candidates.append(d)
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidates.append(os.path.join(meipass, "bibles"))
    if getattr(sys, "frozen", False):
        candidates.append(os.path.join(os.path.dirname(os.path.abspath(sys.executable)), "bibles"))
    else:
        candidates.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bibles"))
    for folder in candidates:
        try:
            os.makedirs(folder, exist_ok=True)
            # 실제로 쓰기 가능한지 확인
            probe = os.path.join(folder, ".write_test")
            with open(probe, "w", encoding="utf-8") as f:
                f.write("")
            os.remove(probe)
            return folder
        except OSError:
            continue
    if settings_dir:
        fallback = os.path.join(settings_dir, "bibles")
        os.makedirs(fallback, exist_ok=True)
        return fallback
    raise OSError("성경 폴더에 쓸 수 없습니다.")


def validate_bible_xml(file_path: str) -> tuple:
    """선택한 파일이 지원하는 성경 XML 형식인지 확인한다.

    반환: (is_valid: bool, message: str)
    """
    if not file_path or not os.path.exists(file_path):
        return False, "파일을 찾을 수 없습니다."
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
    except Exception as e:
        return False, f"XML 형식을 읽지 못했습니다: {e}"
    books = list(root.iter("book"))
    if not books:
        return False, "성경 <book> 항목이 없는 XML 파일입니다."
    has_verse = any(v.text and v.text.strip() for b in books[:3] for v in b.iter("verse"))
    if not has_verse:
        return False, "성경 <verse> 본문이 없는 XML 파일입니다."
    return True, root.attrib.get("translation", os.path.splitext(os.path.basename(file_path))[0])


def bible_search_dirs(base_dir: str = None, settings_dir: str = None) -> list:
    """성경 XML 파일을 찾을 폴더 목록 (사용자 추가 폴더 / 개발 폴더 / PyInstaller _MEIPASS / exe 옆 bibles)."""
    dirs = []
    if settings_dir:
        dirs.append(os.path.join(settings_dir, "bibles"))
    if base_dir:
        dirs.append(os.path.join(base_dir, "bibles"))
    exe_dir = os.path.dirname(os.path.abspath(sys.executable))
    dirs.append(os.path.join(exe_dir, "bibles"))
    here = os.path.dirname(os.path.abspath(__file__))
    dirs.append(os.path.join(here, "bibles"))
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        dirs.append(os.path.join(meipass, "bibles"))
    seen = set()
    result = []
    for d in dirs:
        norm = os.path.normcase(os.path.abspath(d))
        if norm not in seen and os.path.isdir(d):
            seen.add(norm)
            result.append(d)
    return result


def discover_bible_files(base_dir: str = None, settings_dir: str = None) -> list:
    """사용 가능한 성경 역본 목록 [(표시 이름, 파일 경로), ...] 을 반환한다."""
    found = {}
    for folder in bible_search_dirs(base_dir=base_dir, settings_dir=settings_dir):
        try:
            for entry in os.listdir(folder):
                if entry.lower().endswith(".xml"):
                    name = os.path.splitext(entry)[0]
                    if name not in found:
                        found[name] = os.path.join(folder, entry)
        except OSError:
            continue
    preferred = ("개역개정", "NIV", "RCPV")
    ordered = []
    for key in preferred:
        if key in found:
            ordered.append((key, found.pop(key)))
    for key in sorted(found.keys()):
        ordered.append((key, found[key]))
    return ordered


class BibleTranslation:
    """단일 성경 역본 XML 파싱 결과 (권 -> 장 -> 절)."""

    def __init__(self, display_name: str, file_path: str):
        self.display_name = display_name
        self.file_path = file_path
        self.translation_attr = ""
        self.lang = "ko"
        # {book_num: {chapter_num: [(verse_num, text), ...]}}
        self._data = {}
        self._loaded = False

    def load(self):
        if self._loaded:
            return
        tree = ET.parse(self.file_path)
        root = tree.getroot()
        self.translation_attr = root.attrib.get("translation", "")
        self.lang = _detect_lang(self.display_name, self.translation_attr)
        data = {}
        for book_el in root.iter("book"):
            try:
                bnum = int(book_el.attrib.get("number", "0"))
            except ValueError:
                continue
            if bnum <= 0:
                continue
            chapters = data.setdefault(bnum, {})
            for chap_el in book_el.findall("chapter"):
                try:
                    cnum = int(chap_el.attrib.get("number", "0"))
                except ValueError:
                    continue
                if cnum <= 0:
                    continue
                vlist = []
                for v_el in chap_el.findall("verse"):
                    try:
                        vnum = int(v_el.attrib.get("number", "0"))
                    except ValueError:
                        continue
                    vtxt = (v_el.text or "").strip()
                    if vnum > 0 and vtxt:
                        vlist.append((vnum, vtxt))
                if vlist:
                    chapters[cnum] = vlist
        self._data = data
        self._loaded = True

    def books(self) -> list:
        """[(book_num, book_name), ...]"""
        self.load()
        return [(b, book_name_for(b, self.lang)) for b in sorted(self._data.keys())]

    def chapters(self, book_num: int) -> list:
        self.load()
        return sorted(self._data.get(int(book_num), {}).keys())

    def verses(self, book_num: int, chapter_num: int) -> list:
        """[(verse_num, verse_text), ...]"""
        self.load()
        return list(self._data.get(int(book_num), {}).get(int(chapter_num), []))

    def format_verse_slide(self, book_num: int, chapter_num: int, verse_num: int, text: str) -> str:
        """한 절을 송출 슬라이드 문자열로 포맷한다."""
        bname = book_name_for(book_num, self.lang)
        return f"{bname} {chapter_num}:{verse_num}\n{text}"
