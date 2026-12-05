# Qualitative Failure Examples (Q8_0 vs Q2_K)


## gemma2-2b

### mr_mix (English intact at Q2_K, mr_mix failed)

- **class_019** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_mix)` -> Extracted: `Positive` | Output: Answer: Positive
  - `Q2_K (mr_mix)` -> Extracted: `Negative` | Output: Answer: **Negative**

- **class_020** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_mix)` -> Extracted: `Positive` | Output: Answer: Positive
  - `Q2_K (mr_mix)` -> Extracted: `Negative` | Output: Answer: **Negative**   **Explanation:**  The phrase "AC 5 minutes madhe purna bedroom thanda karto" is a negative sentiment.   * **"AC 5 minutes"** suggests a short, unpleasant experience. * **"madhe"** implies a negativ

- **class_040** (`classification`, GT: `Negative`)
  - `Q8_0 (mr_mix)` -> Extracted: `Negative` | Output: Answer: Negative
  - `Q2_K (mr_mix)` -> Extracted: `Positive` | Output: Answer: Positive

### mr_dev (English intact at Q2_K, mr_dev failed)

- **class_023** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_dev)` -> Extracted: `Positive` | Output: Answer: Positive
  - `Q2_K (mr_dev)` -> Extracted: `Negative` | Output: Answer: **Negative**   **Explanation:**  The sentiment in the statement is clearly negative. It expresses a sense of disappointment and reluctance to buy again.   **Here's why it's negative:**  * **"पैशांचा उत्तम मोबदला 

- **class_030** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_dev)` -> Extracted: `Positive` | Output: Answer: Positive   **Explanation:**  The sentence describes a positive experience. Here's why:  * **" त्वरित बदली वस्तू"** means "rapid change of things," which implies a positive change, like receiving something new and
  - `Q2_K (mr_dev)` -> Extracted: `Negative` | Output: Answer: **Negative**   **Explanation:**  The sentence "कोणत्याही त्रासाशिवाय दुसऱ्या दिवशी सकाळी त्वरित बदली वस्तू आली" suggests a negative sentiment.   Here's why:  * **"कोणत्याही त्रासाशिवाय"**: This phrase implies a n

- **class_042** (`classification`, GT: `Negative`)
  - `Q8_0 (mr_dev)` -> Extracted: `Negative` | Output: Answer: Negative
  - `Q2_K (mr_dev)` -> Extracted: `Positive` | Output: Answer: **Positive**   **Explanation:**  The sentence describes a positive action of someone encouraging a positive change.   **Here's why it's positive:**  * **Encouragement:** The sentence implies a positive action of 


## llama3.2-3b

### mr_mix (English intact at Q2_K, mr_mix failed)

- **class_002** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_mix)` -> Extracted: `Positive` | Output: Answer: Positive
  - `Q2_K (mr_mix)` -> Extracted: `Neutral` | Output: Answer: Neutral

- **class_003** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_mix)` -> Extracted: `Positive` | Output: Answer: Positive
  - `Q2_K (mr_mix)` -> Extracted: `Neutral` | Output: Answer: Neutral

- **class_007** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_mix)` -> Extracted: `Positive` | Output: Answer: Positive
  - `Q2_K (mr_mix)` -> Extracted: `The sentence is a list of pros and cons of a product, but it doesn't express a strong emotion or opinion. It's a factual statement, providing information about the product's features, without any emotional tone or bias.` | Output: Neutral  The sentence is a list of pros and cons of a product, but it doesn't express a strong emotion or opinion. It's a factual statement, providing information about the product's features, without any emotional tone 

### mr_dev (English intact at Q2_K, mr_dev failed)

- **class_002** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_dev)` -> Extracted: `भाव: Positive` | Output: भाव: Positive
  - `Q2_K (mr_dev)` -> Extracted: `भाव: Neutral` | Output: भाव: Neutral

- **class_004** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_dev)` -> Extracted: `भाव: Positive` | Output: भाव: Positive
  - `Q2_K (mr_dev)` -> Extracted: `<label> आरामदायक </label>` | Output: उत्कृष्ट साउंड क्वालिटी आणि लांब कॉलसाठी आरामदायक इअर कुशन.  Answer: <label> आरामदायक </label>

- **class_006** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_dev)` -> Extracted: `भाव: Positive` | Output: भाव: Positive
  - `Q2_K (mr_dev)` -> Extracted: `- नकारात्मक: "शिक्षकांनी प` | Output: भाव: Positive, Negative, Neutral  1. **Positive ( सकारात्मक )**: शिक्षकांनी प्रत्येक संकल्पना सोप्या उदाहरणांसह स्पष्ट समजावून सांगितली. 2. **Negative ( नकारात्मक )**: शिक्षकांनी प्रत्येक संकल्पना सोप्या उदाहरणांसह स्पष्


## qwen2.5-3b

### mr_mix (English intact at Q2_K, mr_mix failed)

- **class_002** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_mix)` -> Extracted: `Positive` | Output: Answer: Positive
  - `Q2_K (mr_mix)` -> Extracted: `<label>Sentiment: Neutral` | Output: Answer: <label>Sentiment: Neutral  The statement is a neutral report of a customer support interaction. It describes the time taken to resolve a refund issue without expressing a positive or negative sentiment. The custo

- **class_003** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_mix)` -> Extracted: `<label>Positive</label>` | Output: Answer: <label>Positive</label>
  - `Q2_K (mr_mix)` -> Extracted: `<label>Sentiment: Neutral` | Output: Answer: <label>Sentiment: Neutral  The statement is describing the characteristics of a jacket without expressing a positive or negative sentiment. It is simply stating the features of the jacket. Therefore, it is classi

- **class_004** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_mix)` -> Extracted: `Positive` | Output: Answer: Positive
  - `Q2_K (mr_mix)` -> Extracted: `Sentiment: Neutral` | Output: Answer: Sentiment: Neutral  The statement describes a quality of a device but does not express a positive or negative opinion. It simply states a factual observation. Therefore, the sentiment is best classified as neutra

### mr_dev (English intact at Q2_K, mr_dev failed)

- **class_002** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_dev)` -> Extracted: `Positive` | Output: Answer: Positive  यो वाक्यात शोधले जातो की कस्टमर सपोर्ट आपला सहायता दिले आणि ते आपला प्रश्न तिथी तयार करण्यासाठी मिनिटांत वाढले. या स्थितीनुसार यो वाक्य विरुद्ध नकारला आणि उत्तम विरुद्ध विचार देण्यासाठी वापरले जातो.
  - `Q2_K (mr_dev)` -> Extracted: `<label>` | Output: भाव: Positive  लिहे शेवटी: Answer: <label>  कस्टमर सपोर्टने माझा रिफंडचा प्रश्न दहा मिनिटांत सोडवला असले तिन तिन योग असाझा असले तिन योग असाझा असले तिन योग असाझा असले तिन योग असाझा असले तिन योग असाझा असले तिन योग असाझा अस

- **class_004** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_dev)` -> Extracted: `Positive` | Output: Answer: Positive
  - `Q2_K (mr_dev)` -> Extracted: `<label>` | Output: भाव: Positive  लिहे: Answer: <label>   उत्कृष्ट साउंड क्वालिटी आणि लांब कॉलसाठी आरामदायक इअर कुशन इलायर दुआचाय आरामदायक इच्छाहाय आरामदायक इच्छाहाय दुआचाय आरामदायक इच्छाहाय दुआचाय आरामदायक इच्छाहाय दुआचाय आरामदायक इच्छाहा

- **class_005** (`classification`, GT: `Positive`)
  - `Q8_0 (mr_dev)` -> Extracted: `Positive` | Output: Answer: Positive
  - `Q2_K (mr_dev)` -> Extracted: `<label> "जेवण ताजे, गरम होते आणि वेळेआधीच पोहोचले. ये विनम्हाहाहाच विवाग वाहन आहाथ आही. तर ये वेळेआधीच पोहोचले आणि वेळेआधीच वाहन आहाच विवाग वाहन आहाच वाहन आहाच विवाग वाहन आहाच वाहन आहाच विवाग वाहन आहाच वाहन आहाच विवाग वाहन आहाच वाहन आहाच विवाग वाहन आह` | Output: भाव: Positive  लिहे: Answer: <label> "जेवण ताजे, गरम होते आणि वेळेआधीच पोहोचले. ये विनम्हाहाहाच विवाग वाहन आहाथ आही. तर ये वेळेआधीच पोहोचले आणि वेळेआधीच वाहन आहाच विवाग वाहन आहाच वाहन आहाच विवाग वाहन आहाच वाहन आहाच विवाग
