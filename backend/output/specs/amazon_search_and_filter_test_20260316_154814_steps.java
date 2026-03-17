import org.junit.jupiter.api.*;
import org.openqa.selenium.*;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.support.ui.*;
import java.time.Duration;

// Step Definitions for: Amazon Search and Filter Test
// URL: https://www.amazon.in

public class StepDefinitions {
    WebDriver driver;

    @BeforeEach
    void setUp() {
        driver = new ChromeDriver();
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10));
        driver.get("https://www.amazon.in");
    }

    @AfterEach
    void tearDown() { driver.quit(); }

    @Test
    void search_input_field() {
        driver.findElement(By.name("search input field")).sendKeys("iphone");
    }

    @Test
    void search_results() {
        Assertions.assertTrue(driver.findElement(By.xpath("//*[contains(text(),\"search results\")]")).isDisplayed());
    }

    @Test
    void filter_by_price_above_50000() {
        driver.findElement(By.xpath("//*[contains(text(),\"filter by price above 50000\")]")).click();
    }

    @Test
    void results_list() {
        // TODO: scroll on results list
    }

    @Test
    void first_iphone_product_above_50000() {
        driver.findElement(By.xpath("//*[contains(text(),\"first iphone product above 50000\")]")).click();
    }

    @Test
    void product_page() {
        Assertions.assertTrue(driver.findElement(By.xpath("//*[contains(text(),\"product page\")]")).isDisplayed());
    }

    @Test
    void add_to_cart_button() {
        driver.findElement(By.xpath("//*[contains(text(),\"add to cart button\")]")).click();
    }

    @Test
    void cart() {
        Assertions.assertTrue(driver.findElement(By.xpath("//*[contains(text(),\"cart\")]")).isDisplayed());
    }

    @Test
    void search_input_field() {
        driver.findElement(By.name("search input field")).sendKeys("invalid term");
    }

    @Test
    void no_results_message() {
        Assertions.assertTrue(driver.findElement(By.xpath("//*[contains(text(),\"no results message\")]")).isDisplayed());
    }

    @Test
    void search_input_field() {
        driver.findElement(By.name("search input field")).sendKeys("");
    }

    @Test
    void homepage() {
        Assertions.assertTrue(driver.findElement(By.xpath("//*[contains(text(),\"homepage\")]")).isDisplayed());
    }

}