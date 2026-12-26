  const API_URL = "http://127.0.0.1:8000/predict";
  const $ = id => document.getElementById(id);
  const news = $("news"), check = $("check"), result = $("result");

  function show(type, title, detail) {
    result.className = type;
    $("title").textContent = title;
    $("detail").textContent = detail;
    result.hidden = false;
  }

  function updateCount() {
    const text = news.value.trim();
    $("count").textContent = "الفاظ: " + (text ? text.split(/\s+/).length : 0);
    result.hidden = true;
  }

  news.addEventListener("input", updateCount);
  $("clear").addEventListener("click", () => { news.value = ""; updateCount(); news.focus(); });

  check.addEventListener("click", async () => {
    const text = news.value.trim();
    if (!text) return show("error", "متن خالی ہے", "پہلے خبر کا متن لکھیں۔");

    check.disabled = true;
    check.textContent = "جانچ ہو رہی ہے...";
    result.hidden = true;

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ news: text })
      });
      if (!res.ok) throw new Error("Server error " + res.status);
      const data = await res.json();
      // Text badalne ke baad purana jawab na dikhayein
      if (news.value.trim() !== text) return;

      const note = "یہ ماڈل کا اندازہ ہے، تصدیق کسی معتبر ذریعے سے کریں۔";
      if (data.prediction === "TRUE") show("true", "خبر درست لگتی ہے", note);
      else show("fake", "خبر جعلی لگتی ہے", note);
    } catch (err) {
      show("error", "جواب نہیں ملا", "دیکھیں کہ FastAPI سرور چل رہا ہے۔ (" + err.message + ")");
    } finally {
      check.disabled = false;
      check.textContent = "خبر جانچیں";
    }
  });
