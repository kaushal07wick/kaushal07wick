// Rebuild from repo root with C++17 and libpng.
// c++ -std=c++17 -O3 art/terminal.cpp $(pkg-config --cflags --libs libpng) -o /tmp/terminal &&
// /tmp/terminal
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <png.h>
#include <vector>
using namespace std;
constexpr int W = 540, H = 480, cols = 10, rows = 10;
constexpr double pi = M_PI;
struct V {
  double x, y, z;
  V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
  V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
  V operator*(double k) const { return {x * k, y * k, z * k}; }
  double dot(V b) const { return x * b.x + y * b.y + z * b.z; }
  V unit() const { return *this * (1 / sqrt(dot(*this))); }
};
double clamp01(double x) { return clamp(x, 0., 1.); }
double sq(double x) { return x * x; }
double rr(double x, double y, double w, double h, double r) {
  double u = abs(x) - w + r, v = abs(y) - h + r;
  return sqrt(sq(max(0., u)) + sq(max(0., v))) + min(0., max(u, v)) - r;
}
struct Box {
  V o, size;
  double radius;
  int id;
};
const Box boxes[] = {
    {{-.16, 1.72, .44}, {1.29, 1.46, .36}, .086, 1},
    {{-.16, 1.73, -.54}, {1.24, 1.41, .635}, .093, 2},
    {{-.16, 1.72, .092}, {1.25, 1.42, .038}, .03, 3},
    {{-.16, .185, -.12}, {1.14, .14, .83}, .05, 4},
    {{-.16, .105, 1.57}, {1.49, .099, .454}, .044, 5},
    {{1.69, .117, 1.46}, {.205, .114, .317}, .093, 6},
};
double interval(double x, double d, double s, bool start) {
  return (copysign(s, start ? -d : d) - x) / d;
}
struct Ray {
  double d = 999;
  V p = {}, n = {};
  int id = 0;
};
void hit(Ray &ray, V org, V dir, Box b) {
  V o = org - b.o, s = b.size;
  double t = max(
      {interval(o.x, dir.x, s.x, 1), interval(o.y, dir.y, s.y, 1), interval(o.z, dir.z, s.z, 1)});
  double far = min({interval(o.x, dir.x, s.x, 0), interval(o.y, dir.y, s.y, 0),
                    interval(o.z, dir.z, s.z, 0), ray.d});
  if (t > far)
    return;
  for (int k = 0; k < 9 && t <= far; k++) {
    V p = o + dir * t;
    V q = {copysign(max(abs(p.x) - s.x + b.radius, 0.), p.x),
           copysign(max(abs(p.y) - s.y + b.radius, 0.), p.y),
           copysign(max(abs(p.z) - s.z + b.radius, 0.), p.z)};
    double dist = sqrt(q.dot(q)) - b.radius;
    if (dist < .0003) {
      ray = {t, p, q.unit(), b.id};
      return;
    }
    t += dist;
  }
}
double frac(double t) { return t - floor(t); }
double screen(double x, double y, double t) {
  // Project the terminal onto convex glass.
  double k = 1 + .062 * (x * x + y * y);
  x *= k;
  y *= k;
  double dark = .021 + .05 * max(0., .55 - x + y) + .037 * exp(-sq((x + y - .8) / .3));
  if (t < .305 || t >= .885) {
    double q = x + .35;
    if (abs(abs(y) - (.32 - .84 * q)) < .074 && q > -.02 && q < .44)
      return 1;
    if (x > .12 && x < .57 && abs(y + .29) < .052 && int(t * 20) % 2 == 0)
      return 1;
  } else if (t < .61) {
    // An actual scroll through a small terminal buffer.
    int row = floor((.71 - y) / .155), col = floor((x + .86) / .069);
    if (row >= 0 && col >= 0 && col < 25 && row < 10 && frac((.71 - y) / .155) > .37) {
      int line = row + int((t - .305) * 16);
      int length = (line * 19 + 6) % 20 + 5;
      if (row < 1 + int((t - .305) * 52) && col < length && col >= (line % 3) * 2 &&
          frac((x + .86) / .069) > .13 && ((col + line) % 6 != 2))
        return .66 + .31 * (line % 2);
    }
  } else {
    int bar = round(x * 23);
    double amp = .04 + .55 * sq(sin(8 * x + t * 65)) * abs(sin(t * 29 + bar * .95)) * (1 - x * x);
    if (abs(bar) < 21 && abs(y) < amp && abs(bar - x * 23) < .32)
      return .98;
  }
  if (rr(x + .36, y - .49, .38, .022, .021) < 0)
    return .30;
  return dark + .13 * exp(-sq((y - 1.6 + fmod(t * 10, 3.15)) / .10));
}
double shade(Ray h, double t) {
  auto [x, y, z] = h.p;
  V n = h.n;
  double diffuse = clamp01(n.dot({-.28, .82, .49})), lit = .13 + .80 * diffuse;
  if (h.id == 1) {
    if (n.z > .99) {
      double r = rr(x, y - .29, 1.113, .958, .132);
      if (r < 0) {
        if (r > -.026)
          return .06;
        if (r > -.11)
          return .21 + clamp01(.2 - y * .42 + x * .15) * .75;
        if (r > -.14)
          return .07;
        if (rr(x * (1 + .041 * sq(y - .29)), (y - .29) * (1 + .045 * x * x), .962, .786, .157) > 0)
          return .16;
        return screen(x, y - .29, t);
      }
      if (r < .025)
        return y > .25 ? .93 : .28;
      if (rr(x - .54, y + .97, .54, .047, .021) < 0)
        return .016;
      if (rr(x - .54, y + 1.028, .53, .013, .01) < 0)
        return 1;
      if (sq(x - .977) + sq(y + 1.136) < .0018)
        return .12;
      if (abs(x + .962) < .15 && abs(y + 1.045) < .158) {
        if (abs(x + .962) > .13 || abs(y + 1.045) > .132)
          return .25;
        if (abs(x + .962) < .092 && abs(y + 1.045) < .081)
          return (abs(abs(y + 1.045) - .032 + .73 * (x + 1.011)) < .018 && x < -.951) ||
                         (x > -.95 && abs(y + 1.105) < .015)
                     ? 1
                     : .04;
      }
      if (y < -1.29)
        return .27;
      if (y < -.82 && y > -.824)
        return .78;
      return .83 - .12 * (.5 - x * .26) + .04 * cos(3 * y);
    }
    if (n.y > .999)
      return .94;
    if (n.x < -.99 && z < .22 && z > -.22 && y < 1.29 && y > .84)
      return frac((z + .29) * 17) < .49 ? .04 : .54;
    return lit;
  }
  if (h.id == 2) {
    if (n.y > .98) {
      if (abs(x) < 1.02 && abs(z) < .49 && frac((x + 1.025) * 11) < .53)
        return .15;
      return .84;
    }
    if (n.x < -.99 && z < .57 && z > -.53) {
      if ((y > .82 && y < 1.28) || (y < -.91 && y > -1.27))
        return frac((z + .55) * 13) < .56 ? .02 : .5;
      if (rr(z + .07, y - .36, .318, .124, .053) < 0)
        return y > .42 ? .71 : .15;
    }
    return .88 * lit;
  }
  if (h.id == 3)
    return .07;
  if (h.id == 4)
    return .29 * lit;
  if (h.id == 5) {
    if (n.y > .97) {
      if (abs(z) < .366 && abs(x) < 1.41) {
        double row = (z + .363) / .146;
        int i = floor(row);
        double col = (x + 1.4 + .047 * (i % 2)) / .185;
        bool space = i == 4 && abs(x) < .58;
        if (frac(row) < .23 || (!space && frac(col) < .16))
          return .055;
        if (frac(row) > .84)
          return .28;
        if (!space && frac(row) > .4 && frac(row) < .56 && frac(col) > .44 && frac(col) < .67)
          return .3;
        if (i == int(t * 35) % 5 && int(col) == int(t * 45) % 14)
          return .17;
        return .92;
      }
      return .65;
    }
    return lit * .81;
  }
  if (h.id == 6) {
    if (abs(z + .034) < .018 || (z < -.034 && abs(x) < .014))
      return .05;
    return lit;
  }
  return 0;
}
// A 4x4 ordered dither and 6x9 type cells share the same one-bit image.
int bayer[4][4] = {{0, 8, 2, 10}, {12, 4, 14, 6}, {3, 11, 1, 9}, {15, 7, 13, 5}};
const char *glyphs[] = {"0000000", "0000040", "0000448", "0400040", "000F000", "004F400", "1248421",
                        "0596590", "5F55F50", "69999B6", "69BDB87", "6FF6FF6", "FFFFFFF"};
int hexval(char c) { return c <= '9' ? c - '0' : c - 'A' + 10; }
void render(vector<uint8_t> &canvas, int stride, int x0, int y0, double t) {
  double angle = -.48 - .354 * cos(2 * pi * t), alt = .337 + .057 * sin(2 * pi * t);
  V cam = {sin(angle) * cos(alt), sin(alt), cos(angle) * cos(alt)},
    r = {cos(angle), 0, -sin(angle)},
    up = {-sin(angle) * sin(alt), cos(alt), -cos(angle) * sin(alt)};
  V center = {.08, 1.455, .36};
  const double mag = 101;
  vector<double> lum(W * H), dist(W * H, 999.);
  for (int y = 0; y < H; y++)
    for (int x = 0; x < W; x++) {
      V org = cam * 8 + center + r * ((x - W * .5) / mag) + up * ((H * .5 - y) / mag);
      Ray ray;
      for (auto b : boxes)
        hit(ray, org, cam * (-1), b);
      if (ray.id) {
        lum[y * W + x] = shade(ray, t);
        dist[y * W + x] = ray.d;
      }
    }
  // Orthographic projection of the cords.
  auto wire = [&](V p, double width) {
    V q = p - center;
    int x = round(W * .5 + q.dot(r) * mag), y = round(H * .5 - q.dot(up) * mag);
    for (int i = -3; i <= 3; i++)
      for (int j = -3; j <= 3; j++) {
        if (x + i < 0 || x + i >= W || y + j < 0 || y + j >= H || i * i + j * j > width * width)
          continue;
        int idx = (y + j) * W + (x + i);
        if (8 - q.dot(cam) < dist[idx])
          lum[idx] = (j < 1 ? .75 : .25);
      }
  };
  for (int i = 0; i < 300; i++) {
    double v = i / 299., s = 1 - v;
    wire(V{1.69, .095, 1.152} * (s * s * s) + V{1.78, .055, .5} * (3 * s * s * v) +
             V{2.3, .055, -.49} * (3 * s * v * v) + V{.58, .14, -.55} * (v * v * v),
         1.65);
    wire(V{-1.50, .10, 1.28} * (s * s * s) + V{-2.30, .08, 1.00} * (3 * s * s * v) +
             V{-1.91, .05, .43} * (3 * s * v * v) + V{-1.1, .26, .48} * (v * v * v),
         1.75);
  }
  int edge = 0;
  for (int y = 0; y < H; y += 9)
    for (int x = 0; x < W; x += 6) {
      double total = 0;
      int count = 0;
      for (int j = 0; j < 9 && y + j < H; j++)
        for (int i = 0; i < 6; i++) {
          total += lum[(y + j) * W + x + i];
          count++;
        }
      double mean = total / count;
      if (mean < .0001)
        continue;
      auto glyph = glyphs[clamp(int(12.5 * mean), 0, 12)];
      for (int j = 0; j < 9 && y + j < H; j++)
        for (int i = 0; i < 6; i++) {
          int u = x + i, v = y + j;
          double c = lum[v * W + u];
          bool ink = j > 0 && j < 8 && i > 0 && i < 5 && (hexval(glyph[j - 1]) & (1 << (4 - i)));
          if (c > .15 && c < .91 && abs(c - mean) < .15) {
            c = ink ? 1. : c * .49;
          }
          bool show = c > (bayer[v % 4][u % 4] + .5) / 16.;
          if (show) {
            if (u < 2 || u >= W - 2 || v < 2 || v >= H - 2)
              edge++;
            canvas[(v + y0) * stride + (u + x0) / 8] |= 128 >> ((u + x0) % 8);
          }
        }
    }
  assert(edge == 0);
}
int main() {
  constexpr int w = W * cols, h = H * rows, stride = (w + 7) / 8;
  vector<uint8_t> bits(stride * h, 0);
  for (int i = 0; i < rows * cols; i++)
    render(bits, stride, (i % cols) * W, (i / cols) * H, i / double(rows * cols));
  FILE *f = fopen("art/frames.png", "wb");
  if (!f) {
    perror("art/frames.png");
    return 1;
  }
  auto png = png_create_write_struct(PNG_LIBPNG_VER_STRING, nullptr, nullptr, nullptr);
  auto info = png_create_info_struct(png);
  png_init_io(png, f);
  png_set_IHDR(png, info, w, h, 1, PNG_COLOR_TYPE_PALETTE, 0, 0, 0);
  png_color palette[2] = {{8, 10, 12}, {229, 232, 221}};
  png_set_PLTE(png, info, palette, 2);
  png_set_compression_level(png, 9);
  png_write_info(png, info);
  for (int y = 0; y < h; y++)
    png_write_row(png, bits.data() + y * stride);
  png_write_end(png, info);
  png_destroy_write_struct(&png, &info);
  return fclose(f) != 0;
}
