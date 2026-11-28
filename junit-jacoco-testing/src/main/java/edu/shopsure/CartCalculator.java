package edu.shopsure;

import java.math.BigDecimal;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;

public class CartCalculator {
    private final Map<String, Integer> cart = new HashMap<>();
    private final Map<String, Integer> stock = new HashMap<>();
    private final Map<String, BigDecimal> prices = new HashMap<>();

    public void setProduct(String productId, BigDecimal price, int stockQuantity) {
        Objects.requireNonNull(productId, "productId");
        Objects.requireNonNull(price, "price");
        if (price.compareTo(BigDecimal.ZERO) < 0) {
            throw new IllegalArgumentException("Price cannot be negative");
        }
        if (stockQuantity < 0) {
            throw new IllegalArgumentException("Stock cannot be negative");
        }
        prices.put(productId, price);
        stock.put(productId, stockQuantity);
    }

    public void addItem(String productId, int quantity) {
        validateProductAndQuantity(productId, quantity);
        int current = cart.getOrDefault(productId, 0);
        if (current + quantity > stock.get(productId)) {
            throw new IllegalArgumentException("Requested quantity exceeds available stock");
        }
        cart.put(productId, current + quantity);
    }

    public void updateItem(String productId, int quantity) {
        validateProductAndQuantity(productId, quantity);
        if (quantity > stock.get(productId)) {
            throw new IllegalArgumentException("Requested quantity exceeds available stock");
        }
        cart.put(productId, quantity);
    }

    public void removeItem(String productId) {
        validateProduct(productId);
        cart.remove(productId);
    }

    public BigDecimal calculateSubtotal() {
        BigDecimal subtotal = BigDecimal.ZERO;
        for (Map.Entry<String, Integer> line : cart.entrySet()) {
            subtotal = subtotal.add(prices.get(line.getKey()).multiply(BigDecimal.valueOf(line.getValue())));
        }
        return subtotal;
    }

    public int getItemCount() {
        return cart.values().stream().mapToInt(Integer::intValue).sum();
    }

    public boolean isEmpty() {
        return cart.isEmpty();
    }

    public void clear() {
        cart.clear();
    }

    private void validateProductAndQuantity(String productId, int quantity) {
        validateProduct(productId);
        if (quantity < 1) {
            throw new IllegalArgumentException("Quantity must be at least 1");
        }
    }

    private void validateProduct(String productId) {
        if (!prices.containsKey(productId) || !stock.containsKey(productId)) {
            throw new IllegalArgumentException("Product not found");
        }
    }
}
