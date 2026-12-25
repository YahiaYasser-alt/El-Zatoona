# CSE472s — Digital Image Processing (Assignments 1 & 2)

# CSE472s — DIP Assignment 1

<center><font size = 8><b>Digital Image Processing</b></font></center><br/><br/>
<center><font size = 6><b>Assignment 1</b></font></center>

```python
import cv2
import numpy as np
from matplotlib import pyplot as plt
%matplotlib inline
```

# 1. Histogram Equalization

Histogram equalization is the process used to transfer the gray levels so that the histogram of the resulting image is equalized to be a constant (theoretically).
<font size="5"><p style="text-align: center;">$s_{k} = T(r_{k}) = \frac{L-1}{MN}\sum \limits _{j=1} ^{k}n_{j}$</p></font><br/>
<font size="3">where:<br/>s: is the output intensity<br/> k: is the intensity level contour = $ 0, 1, 2,....., L - 1$<br/>  L: total number of intensity levels<br/>  $n_{j}$: histogram result at intensity j (pixels number of intensity j)<br/>$MN$: is the image size</font><br/><br/>
<font size="3">*In this section, you will apply histogram equalization algorithm on a low-contrast image.*</font>

```python
# Read the low_contrast image
low_contrast = cv2.imread("low_contrast_image.jpg", cv2.IMREAD_GRAYSCALE)

# TODO: Display the low contrast image using plt. Note that it is a grayscale image

plt.figure(figsize=(6, 6))
plt.imshow(low_contrast, cmap="gray", vmin=0, vmax=255)
plt.title("Low Contrast Image")
plt.axis("off")
plt.show()
```

```python
# TODO: Find the histogram of the image
hist = cv2.calcHist([low_contrast], [0], None, [256], [0, 256])

# TODO: Plot the histogram with x-label: Intensity, y-label: Pixels number, title: Histogram of low contrast image

plt.figure(figsize=(8, 5))
plt.plot(hist, color="black")
plt.xlim([0, 256])
plt.xlabel("Intensity")
plt.ylabel("Pixels number")
plt.title("Histogram of low contrast image")
plt.grid(True, linestyle="--", alpha=0.5)
plt.show()
```

```python
# Convert the histogram array to 1D
h = hist.ravel()
# Create a copy of the original image
equalized_image = np.copy(low_contrast)

# Initialize sum, L, M, N
sum = 0
L = h.shape[0]
M, N = low_contrast.shape

# Create an empty vector to hold the transformation function points
T = np.zeros((256, 1), np.uint8)
```

```python
# TODO: Loop over 1D array of histogram to calculate s value of each k
for k in range(L):
    sum += h[k]
    s = round(((L - 1) / (M * N)) * sum)
    T[k] = s

equalized_image = T[low_contrast]
```

```python
# TODO: Plot the transformation function
plt.figure(figsize=(7, 5))
plt.plot(np.arange(L), T.ravel(), color="blue", linewidth=2)
plt.title("Transformation Function T(r)")
plt.xlabel("Input Intensity r")
plt.ylabel("Output Intensity s")
plt.xlim([0, 255])
plt.ylim([0, 255])
plt.grid(True, linestyle="--", alpha=0.6)
plt.show()
```

```python
# TODO: Plot the histogram after equalization
# Use x-label: Intensity, y-label: Pixels number, title: Histogram of equalized image
hist_eq = cv2.calcHist([equalized_image], [0], None, [256], [0, 256])

plt.figure(figsize=(8, 5))
plt.plot(hist_eq, color="black")
plt.xlim([0, 256])
plt.xlabel("Intensity")
plt.ylabel("Pixels number")
plt.title("Histogram of equalized image")
plt.grid(True, linestyle="--", alpha=0.5)
plt.show()
```

```python
# TODO: Display the low contrast and the new equalized images using plt
plt.figure(figsize=(12, 6))

plt.subplot(1, 2, 1)
plt.imshow(low_contrast, cmap="gray", vmin=0, vmax=255)
plt.title("Low Contrast Image")
plt.axis("off")

plt.subplot(1, 2, 2)
plt.imshow(equalized_image, cmap="gray", vmin=0, vmax=255)
plt.title("Equalized Image")
plt.axis("off")

plt.tight_layout()
plt.show()
```

# 2. Medical Imaging

Image processing has become a cornerstone in the medical field improving the way healthcare professionals diagnose and treat patients. By leveraging advanced algorithms and imaging techniques, medical image processing allows for detailed, non-invasive exploration exploration of the human body.<br/><br/>
One of the key benefits of medical image processing is its ability to enhance the clarity and detail of medical images.<br/>In this section, you will apply some image enhancement techniques to improve the quality of a medical image.

```python
# Read the medical image
medical_image = cv2.imread("medical.png", cv2.IMREAD_GRAYSCALE)
# TODO: Create a pipeline to enhance the quality of the medical image
#       Support your answer with various useful plots

denoised = cv2.medianBlur(medical_image, 3)

clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
clahe_enhanc

---

# CSE472s — DIP Assignment 2

<center><font size = 8><b>Digital Image Processing</b></font></center><br\><br\>
<center><font size = 6><b>Assignment 2: Morphological Image Processing</b></font></center>

```python
import cv2
import numpy as np
from matplotlib import pyplot as plt
import pylab

pylab.rcParams['figure.figsize'] = [15.,10.]

%matplotlib inline
```

### Question 11
Propose a pipeline to replace the morning background of the left image with the
night background of the right image.
<img src="Q11.PNG" alt="drawing" width="700"/>

```python
# TODO: Read the morning and evening images
morning = cv2.imread("morning.jpg")
evening = cv2.imread("evening.jpg")
evening = cv2.resize(evening, (morning.shape[1], morning.shape[0]))

# TODO: Replace the morning background with the evening background
gray = cv2.cvtColor(morning, cv2.COLOR_BGR2GRAY)
_, mask = cv2.threshold(gray, 212, 255, cv2.THRESH_BINARY)

k1 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
k2 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k1)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k2)

num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
sky_label = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
sky_mask = (labels == sky_label).astype(np.uint8) * 255

contours, _ = cv2.findContours(sky_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
cv2.drawContours(sky_mask, contours, -1, 255, -1)

result = morning.copy()
result[sky_mask == 255] = evening[sky_mask == 255]

# TODO: Display the final image
plt.figure(figsize=(10, 8))
plt.imshow(cv2.cvtColor(result, cv2.COLOR_BGR2RGB))
plt.axis("off")
plt.show()
```

### Question 12
Design an image processing pipeline for highlighting the
coins available in the following image as shown:
<img src="Q12.PNG" alt="drawing" width="700"/>
<b>Note: </b>Represent both boundaries as circles.

```python
# TODO: Read the coins image
coins = cv2.imread("coins.png")
coins = cv2.cvtColor(coins, cv2.COLOR_BGR2RGB)
gray = cv2.cvtColor(coins, cv2.COLOR_RGB2GRAY)

# TODO: Add red boundary for the large coins and blue boundary for small coins
_, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, k)
contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
filled = np.zeros_like(thresh)
cv2.drawContours(filled, contours, -1, 255, -1)
filled = cv2.morphologyEx(filled, cv2.MORPH_OPEN, k)

large = cv2.morphologyEx(filled, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (53, 53)))
small = cv2.subtract(filled, large)
small = cv2.morphologyEx(small, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))

out = coins.copy()
for c in cv2.findContours(large, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
    (x, y), r = cv2.minEnclosingCircle(c)
    cv2.circle(out, (round(x), round(y)), round(r), (255, 0, 0), 3)

for c in cv2.findContours(small, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
    (x, y), r = cv2.minEnclosingCircle(c)
    cv2.circle(out, (round(x), round(y)), round(r), (0, 0, 255), 3)

# TODO: Display the final image
plt.figure(figsize=(6, 5))
plt.imshow(out)
plt.axis("off")
plt.show()
```
