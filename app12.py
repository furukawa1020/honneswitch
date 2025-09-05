
from flask import Flask, render_template, request
import sudachipy
from sudachipy import tokenizer, dictionary

app = Flask(__name__)


# 敬語→カジュアル変換辞書
KEIGO_DICT = {
	"ます": "る",
	"です": "だ",
	"ございます": "ある",
	"ください": "ちょうだい",
	"いただきます": "もらう",
	"いただく": "もらう",
	"致します": "する",
	"申し上げます": "言う",
	"存じます": "思う",
	"拝見します": "見る",
	"伺います": "聞く",
	"お待ちください": "待ってて",
	"お越しください": "来て",
	"お伝えします": "言うね",
	"承知しました": "わかった",
	"かしこまりました": "了解",
	"よろしくお願いいたします": "よろしく",
	"お世話になっております": "どうも",
	"ご連絡いたします": "連絡するね",
	"ご確認ください": "確認してね",
	"ご検討ください": "考えてみて",
	"ご教示ください": "教えて",
	"ご指摘ください": "指摘して",
	"ご返信ください": "返事して",
}

# 敬語→本音変換辞書（カジュアル度高い場合）
HONNE_DICT = {
	"ご確認ください": "ちゃんと見てくれないと困るよ",
	"ご返信いただけますと幸いです": "早く返事ほしいな",
	"何卒よろしくお願いいたします": "頼むからよろしくね",
	"ご教示ください": "分からないから教えて！",
	"ご検討ください": "本気で考えてほしい！",
	"お世話になっております": "いつも助かってるよ",
	"ご連絡いたします": "すぐ連絡するから待ってて",
	"ご指摘ください": "遠慮なく言って！",
	"承知しました": "了解！任せて",
	"かしこまりました": "OK！",
	"よろしくお願いいたします": "頼む！",
	"お待ちください": "待っててね、急ぐから",
	"お越しください": "絶対来てね",
	"ご不明点がございましたらご教示ください": "分からなかったらすぐ聞いて！",
}


def keigo_to_casual(text, level):
	"""
	敬語の文章をカジュアル/本音に変換する関数。
	SudachiPyで形態素解析し、敬語表現を辞書で置換。
	level: 0（敬語）～100（超本音）
	"""
	# 本音変換（カジュアル度高い場合はフレーズ単位で本音化）
	if level >= 70:
		for k, v in HONNE_DICT.items():
			if k in text:
				text = text.replace(k, v)
	tokenizer_obj = dictionary.Dictionary().create()
	mode = tokenizer.Tokenizer.SplitMode.C
	tokens = tokenizer_obj.tokenize(text, mode)
	result = []
	for token in tokens:
		surface = token.surface()
		# 辞書にあれば置換
		if surface in KEIGO_DICT:
			casual = KEIGO_DICT[surface]
			# カジュアル度で語尾調整
			if level < 30:
				result.append(surface)  # ほぼ敬語
			elif level < 70:
				result.append(casual)   # 普通
			else:
				# 超カジュアルは語尾を「ね」「よ」などに
				result.append(casual + "よ")
		else:
			result.append(surface)
	casual_text = "".join(result)
	# カジュアル度でコメント
	if level < 30:
		casual_text += "（ちょっとだけカジュアル）"
	elif level < 70:
		casual_text += "（普通にカジュアル）"
	else:
		casual_text += "（本音全開！）"
	return casual_text

@app.route('/', methods=['GET', 'POST'])
def index():
	result = None
	if request.method == 'POST':
		text = request.form.get('text', '')
		level = int(request.form.get('casual_level', 50))
		result = keigo_to_casual(text, level)
	return render_template('index.html', result=result)

if __name__ == '__main__':
	app.run(debug=True)
