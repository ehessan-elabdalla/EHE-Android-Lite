from pathlib import Path

p = Path("nekodroid-src/testapps/counter/src/com/neko/counter/MainActivity.java")
s = p.read_text(encoding="utf-8")
old = """    private int count = 0;
    private long totalTaps = 0L;
    private TextView label;"""
new = """    private int count = 0;
    private long totalTaps = 0L;
    private TextView label;
    private android.content.SharedPreferences savedState;"""
assert old in s
s = s.replace(old, new, 1)
old = """        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        label = (TextView) findViewById(R.id.count_label);"""
new = """        super.onCreate(savedInstanceState);
        savedState = getSharedPreferences("neko-counter-persistence-test", MODE_PRIVATE);
        count = savedState.getInt("count", 0);
        totalTaps = savedState.getLong("totalTaps", 0L);
        setContentView(R.layout.activity_main);
        label = (TextView) findViewById(R.id.count_label);"""
assert old in s
s = s.replace(old, new, 1)
old = """    private void update() {
        label.setText(String.valueOf(count));
        label.setTextColor(count % 2 == 0 ? 0xFF3F51B5 : 0xFFE91E63);
    }"""
new = """    private void update() {
        label.setText(String.valueOf(count));
        label.setTextColor(count % 2 == 0 ? 0xFF3F51B5 : 0xFFE91E63);
        if (savedState != null) {
            savedState.edit()
                .putInt("count", count)
                .putLong("totalTaps", totalTaps)
                .commit();
        }
    }"""
assert old in s
s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")
print("Patched Neko Counter to persist count and tap total through Android SharedPreferences.")
