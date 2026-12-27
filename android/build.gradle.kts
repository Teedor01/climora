// AGP 9 has built-in Kotlin support, so org.jetbrains.kotlin.android is not applied.
// This line pins the Kotlin version that AGP compiles with.
buildscript {
    dependencies {
        classpath(libs.kotlin.gradle.plugin)
    }
}

plugins {
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.kotlin.compose) apply false
    alias(libs.plugins.kotlin.serialization) apply false
    alias(libs.plugins.google.services) apply false
}
