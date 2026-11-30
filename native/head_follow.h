// SPDX-License-Identifier: AGPL-3.0-only
#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>

namespace p5m {

struct HeadFollowStep
{
	float yaw = 0.0f;
	float pitch = 0.0f;
	float position_fraction = 0.0f;
};

class HeadFollowFilter
{
public:
	void Reset()
	{
		last_frame_ = hold_until_ = 0;
		turning_ = translating_ = false;
	}

	static float HeadingError(float target, float current)
	{
		return std::remainder(target - current, 6.283185307f);
	}

	HeadFollowStep Advance(int64_t display_time, float yaw_error, float pitch_error,
			float position_error, bool interacting)
	{
		const int64_t previous_frame = last_frame_;
		last_frame_ = display_time;
		if(interacting)
			hold_until_ = display_time + 300'000'000;
		if(previous_frame <= 0 || display_time <= previous_frame || display_time <= hold_until_)
			return {};

		const float dt = static_cast<float>(display_time - previous_frame) * 1e-9f;
		if(dt > 0.1f)
			return {};

		// Hysteresis absorbs small head movement and keeps a turn settling
		// until the panel is close to the centre.
		const float angle = std::hypot(yaw_error, pitch_error);
		constexpr float degrees = 0.01745329252f;
		turning_ = angle > (turning_ ? 0.5f : 4.0f) * degrees;
		translating_ = position_error > (translating_ ? 0.006f : 0.025f);
		const float blend = -std::expm1(-dt / 0.6f);
		const float rotation = turning_ ? std::min(blend, 45.0f * degrees * dt / angle) : 0.0f;
		const float position = translating_ ? std::min(blend, 0.65f * dt / position_error) : 0.0f;
		return {rotation * yaw_error, rotation * pitch_error, position};
	}

private:
	int64_t last_frame_ = 0;
	int64_t hold_until_ = 0;
	bool turning_ = false;
	bool translating_ = false;
};

} // namespace p5m
