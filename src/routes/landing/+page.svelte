
<script>
 import * as m from '$lib/paraglide/messages.js';
 import {
  ArrowUpRight, ArrowRight, Search, BriefcaseBusiness, Users,
  MessageCircle, Star, ShieldCheck, MapPin, ChevronDown,
  Wrench, Zap, Paintbrush, Construction, Trees, Sparkles,
  Monitor, Hammer, House
 } from '@lucide/svelte';

 let { data } = $props();

 const categoryTranslations = {
  sanitaer: {
   name: m.landing_sanitaer_name(),
   description: m.landing_sanitaer_description(),
   examples: [m.landing_sanitaer_example1(), m.landing_sanitaer_example2(), m.landing_sanitaer_example3()]
  },
  elektrotechnik: {
   name: m.landing_elektrotechnik_name(),
   description: m.landing_elektrotechnik_description(),
   examples: [m.landing_elektrotechnik_example1(), m.landing_elektrotechnik_example2(), m.landing_elektrotechnik_example3()]
  },
  malerarbeiten: {
   name: m.landing_malerarbeiten_name(),
   description: m.landing_malerarbeiten_description(),
   examples: [m.landing_malerarbeiten_example1(), m.landing_malerarbeiten_example2(), m.landing_malerarbeiten_example3()]
  },
  bau: {
   name: m.landing_bau_name(),
   description: m.landing_bau_description(),
   examples: [m.landing_bau_example1(), m.landing_bau_example2(), m.landing_bau_example3()]
  },
  holzarbeiten: {
   name: m.landing_holzarbeiten_name(),
   description: m.landing_holzarbeiten_description(),
   examples: [m.landing_holzarbeiten_example1(), m.landing_holzarbeiten_example2(), m.landing_holzarbeiten_example3()]
  },
  garten: {
   name: m.landing_garten_name(),
   description: m.landing_garten_description(),
   examples: [m.landing_garten_example1(), m.landing_garten_example2(), m.landing_garten_example3()]
  },
  reinigung: {
   name: m.landing_reinigung_name(),
   description: m.landing_reinigung_description(),
   examples: [m.landing_reinigung_example1(), m.landing_reinigung_example2(), m.landing_reinigung_example3()]
  },
  design: {
   name: m.landing_design_name(),
   description: m.landing_design_description(),
   examples: [m.landing_design_example1(), m.landing_design_example2(), m.landing_design_example3()]
  },
  digital: {
   name: m.landing_digital_name(),
   description: m.landing_digital_description(),
   examples: [m.landing_digital_example1(), m.landing_digital_example2(), m.landing_digital_example3()]
  }
 };

 let categories = $derived(
  data.categories.map(category => ({
   ...category,
   ...categoryTranslations[category.slug]
  }))
 );

 const categoryIcons = [
  Wrench, Zap, Paintbrush, Construction, Hammer,
  Trees, Sparkles, Paintbrush, Monitor
 ];

 const categoryImages = [
  'https://images.unsplash.com/photo-1607472586893-edb57bdc0e39?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1562259949-e8e7689d7828?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1503387762-592deb58ef4e?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1601058268499-e5266a7c8b47?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1416879595882-3373a0480b5b?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1541961017774-22349e4a1262?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=900&q=80'
 ];

 let openFaq = $state(null);
 let searchQuery = $state('');

 let faqs = $derived([
  { question: m.landing_faq1_question(), answer: m.landing_faq1_answer() },
  { question: m.landing_faq2_question(), answer: m.landing_faq2_answer() },
  { question: m.landing_faq3_question(), answer: m.landing_faq3_answer() },
  { question: m.landing_faq4_question(), answer: m.landing_faq4_answer() },
  { question: m.landing_faq5_question(), answer: m.landing_faq5_answer() },
  { question: m.landing_faq6_question(), answer: m.landing_faq6_answer() },
  { question: m.landing_faq7_question(), answer: m.landing_faq7_answer() }
 ]);
</script>

<svelte:head>
 <title>{m.landing_seo_title()}</title>
 <meta name="description" content={m.landing_seo_description()} />
 <meta name="keywords" content={m.landing_seo_keywords()} />
 <meta name="robots" content="index, follow" />
 <meta property="og:title" content={m.landing_seo_title()} />
 <meta property="og:description" content={m.landing_seo_description()} />
 <meta property="og:type" content="website" />
</svelte:head>


<div class="nextjob-landing overflow-hidden bg-[#F5F1EE] text-[#2A2E38]">

 <!-- HERO -->
 <section class="relative isolate overflow-hidden bg-[#F5F1EE] px-5 pb-20 pt-16 sm:px-8 md:px-[7%] md:pb-28 md:pt-24">
  <div class="absolute right-0 top-0 -z-10 h-full w-[35%] bg-[#E9EDE7]"></div>
  <div class="absolute right-[8%] top-12 -z-10 h-32 w-32 border border-[#A8B79E] md:h-48 md:w-48"></div>

  <div class="mx-auto grid max-w-[1440px] items-center gap-14 lg:grid-cols-[1.08fr_0.92fr] lg:gap-10">
   <div class="relative z-10">
    <h1 class="max-w-[800px] text-5xl font-extrabold leading-[1.02] tracking-[-3px] sm:text-6xl md:text-7xl lg:text-[82px]">
     {m.home_hero_title1()}
     <span class="block text-[#62AA97]">{m.landing_hero_right()}</span>
     <span class="block">{m.landing_hero_people()}</span>
    </h1>

    <!-- Hero images -->
    <div class="hidden"></div>
   </div>

   <div class="relative mx-auto w-full max-w-[650px] pb-12 pl-4 pt-4 lg:ml-auto">
    <div class="grid grid-cols-[1.1fr_0.9fr] gap-3">
     <div class="relative row-span-2 min-h-[420px] overflow-hidden bg-[#D8DED6] md:min-h-[540px]">
      <img src="https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=1000&q=85" alt="Handwerker bei lokaler Arbeit" class="absolute inset-0 h-full w-full object-cover"/>
      <div class="absolute inset-0 bg-gradient-to-t from-[#202A2F]/75 via-transparent to-transparent"></div>
      <div class="absolute bottom-7 left-6 right-6 text-white">
       <span class="mb-3 block text-xs font-bold uppercase tracking-[2px] text-[#A8B79E]">NEXTJOB / SHKODËR</span>
       <p class="mb-0 max-w-[280px] text-3xl font-bold leading-tight md:text-4xl">{m.landing_local_services()}</p>
      </div>
     </div>

     <div class="relative min-h-[205px] overflow-hidden bg-[#DDE5DF] md:min-h-[260px]">
      <img src="https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=700&q=85" alt="Elektriker bei der Arbeit" class="absolute inset-0 h-full w-full object-cover"/>
      <div class="absolute inset-0 bg-[#2A2E38]/15"></div>
      <div class="absolute bottom-4 left-4 bg-white px-4 py-3 text-base font-bold text-[#2A2E38]">{m.landing_elektrotechnik_name()}</div>
     </div>

     <div class="relative min-h-[205px] overflow-hidden bg-[#DDE5DF] md:min-h-[260px]">
      <img src="https://images.unsplash.com/photo-1416879595882-3373a0480b5b?auto=format&fit=crop&w=700&q=85" alt="Gartenarbeit" class="absolute inset-0 h-full w-full object-cover"/>
      <div class="absolute inset-0 bg-[#2A2E38]/15"></div>
      <div class="absolute bottom-4 left-4 bg-white px-4 py-3 text-base font-bold text-[#2A2E38]">{m.landing_garten_name()}</div>
     </div>
    </div>
   </div>
  </div>

  <div class="mx-auto mt-20 flex max-w-[1440px] flex-wrap items-center justify-between gap-4 border-t border-[#2A2E38]/15 pt-6">
   <span class="text-sm font-bold uppercase tracking-[2px] text-[#777982]">NEXTJOB COMMUNITY</span>
   <span class="text-sm font-bold tracking-[2px] text-[#62AA97]">LOCAL SERVICES / SHKODËR</span>
  </div>
 </section>
