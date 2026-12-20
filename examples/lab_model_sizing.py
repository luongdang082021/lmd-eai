"""Lab: ước tính bộ nhớ để chạy model cục bộ: trọng số + KV cache + dự phòng.
Số lớp, số đầu KV, kích thước đầu lấy từ cấu hình model (config.json); dưới đây là giá trị công bố
cho Llama 3 8B và 70B, hãy kiểm tra lại với model bạn dùng. Kết quả chỉ là ước lượng bậc độ lớn.
Chạy: python lab_model_sizing.py
"""

from __future__ import annotations

GIB = 1024**3


def weights_gib(params_billion: float, bits: float) -> float:
    """Trọng số: số tham số x số bit / 8. Lượng tử hóa kiểu Q4 dùng ~4,5-5 bit hiệu dụng do siêu dữ liệu."""
    return params_billion * 1e9 * bits / 8 / GIB


def kv_cache_gib(
    layers: int,
    kv_heads: int,
    head_dim: int,
    ctx_tokens: int,
    batch: int = 1,
    bytes_per_value: int = 2,
) -> float:
    """KV cache = 2 (K và V) x lớp x đầu KV x kích thước đầu x token x batch x byte."""
    return 2 * layers * kv_heads * head_dim * ctx_tokens * batch * bytes_per_value / GIB


def total_gib(
    params_billion: float,
    bits: float,
    layers: int,
    kv_heads: int,
    head_dim: int,
    ctx_tokens: int,
    batch: int = 1,
    overhead: float = 0.10,
) -> float:
    base = weights_gib(params_billion, bits) + kv_cache_gib(
        layers, kv_heads, head_dim, ctx_tokens, batch
    )
    return base * (1 + overhead)


MODELS = {"llama3-8b": (8.0, 32, 8, 128), "llama3-70b": (70.0, 80, 8, 128)}

if __name__ == "__main__":
    for name, (params, layers, kv_heads, head_dim) in MODELS.items():
        for bits in (16, 8, 4.5):
            for ctx in (4096, 8192):
                gib = total_gib(params, bits, layers, kv_heads, head_dim, ctx)
                print(
                    f"{name:<11} {bits:>4} bit ctx={ctx:<5} ~ {gib:6.1f} GiB "
                    f"(KV cache {kv_cache_gib(layers, kv_heads, head_dim, ctx):.2f} GiB)"
                )
