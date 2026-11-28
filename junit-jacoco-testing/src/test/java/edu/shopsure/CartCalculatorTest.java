package edu.shopsure;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

import static org.junit.jupiter.api.Assertions.*;

class CartCalculatorTest {
    private CartCalculator cart;

    @BeforeEach
    void setUp() {
        cart = new CartCalculator();
        cart.setProduct("p1", new BigDecimal("39.99"), 12);
        cart.setProduct("p2", new BigDecimal("18.50"), 20);
    }

    @Test
    void addItemCalculatesSubtotalAndItemCount() {
        cart.addItem("p1", 2);

        assertEquals(new BigDecimal("79.98"), cart.calculateSubtotal());
        assertEquals(2, cart.getItemCount());
        assertFalse(cart.isEmpty());
    }

    @Test
    void addingMoreThanStockIsRejected() {
        IllegalArgumentException error =
                assertThrows(IllegalArgumentException.class, () -> cart.addItem("p1", 13));

        assertEquals("Requested quantity exceeds available stock", error.getMessage());
        assertTrue(cart.isEmpty());
    }

    @Test
    void updatingQuantityReplacesPreviousQuantity() {
        cart.addItem("p1", 1);
        cart.updateItem("p1", 3);

        assertEquals(3, cart.getItemCount());
        assertEquals(new BigDecimal("119.97"), cart.calculateSubtotal());
    }

    @Test
    void removingTheOnlyItemMakesCartEmpty() {
        cart.addItem("p2", 2);
        cart.removeItem("p2");

        assertTrue(cart.isEmpty());
        assertEquals(0, cart.getItemCount());
        assertEquals(BigDecimal.ZERO, cart.calculateSubtotal());
    }

    @Test
    void unknownProductAndInvalidQuantityAreRejected() {
        assertThrows(IllegalArgumentException.class, () -> cart.addItem("missing", 1));
        assertThrows(IllegalArgumentException.class, () -> cart.addItem("p1", 0));
    }

    @Test
    void clearAndSetProductCoverCartResetAndValidation() {
        cart.addItem("p1", 2);
        cart.clear();

        assertTrue(cart.isEmpty());
        assertThrows(IllegalArgumentException.class,
                () -> cart.setProduct("bad", new BigDecimal("-1.00"), 5));
        assertThrows(IllegalArgumentException.class,
                () -> cart.setProduct("bad", new BigDecimal("1.00"), -1));
    }
}
