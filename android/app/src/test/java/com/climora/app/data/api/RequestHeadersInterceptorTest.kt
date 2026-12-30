package com.climora.app.data.api

import mockwebserver3.MockResponse
import mockwebserver3.MockWebServer
import okhttp3.Request
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test

class RequestHeadersInterceptorTest {
    private val server = MockWebServer()

    @Before
    fun start() {
        server.start()
        server.enqueue(MockResponse.Builder().code(200).build())
    }

    @After
    fun stop() {
        server.close()
    }

    private fun send(token: String?) {
        val client = ApiClientFactory.okHttpClient("0.1.0 (1)") { token }
        client.newCall(Request.Builder().url(server.url("/")).build()).execute().close()
    }

    @Test
    fun `adds the standard headers and the bearer token`() {
        send("test-token")
        val headers = server.takeRequest().headers

        assertEquals("application/json", headers["Accept"])
        assertEquals("0.1.0 (1)", headers["X-App-Version"])
        assertEquals("Bearer test-token", headers["Authorization"])
    }

    @Test
    fun `sends no authorization header when signed out`() {
        send(null)

        assertNull(server.takeRequest().headers["Authorization"])
    }
}
